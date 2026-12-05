"""Configurable 2.5D relationship template: bottleneck or feedback loop.

Coordinates use a 1920 x 1080 design canvas; output may be any even 16:9 size.
No network, host fonts, inherited workspace paths, or model API at render time.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
from functools import lru_cache

import numpy as np
import PIL
from PIL import Image, ImageColor, ImageDraw, ImageFont, ImageFilter
from fontTools.ttLib import TTFont

W, H = 1920, 1080
VERSION = "0.2.0"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def dump(path, value):
    Path(path).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def smooth(q):
    q = max(0., min(1., q))
    return q * q * (3 - 2 * q)


def progress(t, span):
    return smooth((t - span[0]) / (span[1] - span[0]))


def mix(a, b, p):
    return np.asarray(a) * (1 - p) + np.asarray(b) * p


def opacity(t, cue):
    a, b = cue["at"]
    if t < a or t >= b:
        return 0.
    fi, fo = cue.get("fade", [0, 0])
    return (smooth((t-a)/fi) if fi else 1.) * (smooth((b-t)/fo) if fo else 1.)


class Project:
    def __init__(self, config):
        self.config_path = Path(config).resolve()
        self.root = self.config_path.parent
        self.c = json.loads(self.config_path.read_text(encoding="utf-8"))
        self.assets = {}
        self._validate()
        self.objects = {o["id"]: o for o in self.c["scene"]["objects"]}
        self.fonts = {}
        for name, spec in self.c["fonts"].items():
            path = self.asset(spec["file"])
            index = spec.get("index", 0)
            ft = TTFont(str(path), fontNumber=index)
            cmap = ft.getBestCmap() or {}
            self.fonts[name] = (path, index, set(cmap))
            ft.close()
        self.base = self._make_base()
        self.base_array = np.asarray(self.base)
        self.mask = self._make_mask()
        self.ay, self.ax = np.where(self.mask > .02)
        self.bounds_count, self.min_margin = 0, float("inf")
        self._check_glyphs()

    def asset(self, relative):
        p = Path(relative)
        if p.is_absolute():
            raise ValueError(f"资产请使用相对配置文件的路径：{relative}")
        p = (self.root / p).resolve()
        if not p.is_file():
            raise ValueError(f"缺少资产：{relative}")
        self.assets[relative] = {"sha256": sha(p), "bytes": p.stat().st_size}
        return p

    def _validate(self):
        c = self.c
        allowed = {"schema_version", "name", "output", "palette", "fonts", "scene", "timeline", "texts", "audio", "qa"}
        if set(c) != allowed:
            raise ValueError(f"配置字段不匹配：缺少 {allowed-set(c)}；未知 {set(c)-allowed}")
        if c["schema_version"] != 1:
            raise ValueError("schema_version 必须为 1")
        def finite(x):
            if isinstance(x, float) and not math.isfinite(x):
                raise ValueError("配置不能含 NaN / Infinity")
            if isinstance(x, dict):
                for v in x.values(): finite(v)
            if isinstance(x, list):
                for v in x: finite(v)
        finite(c)
        out = c["output"]
        self.width, self.height, self.fps = out["width"], out["height"], out["fps"]
        self.duration = c["timeline"]["duration"]
        if not all(type(v) is int and v > 0 for v in [self.width, self.height, self.fps]):
            raise ValueError("宽、高、fps 必须为正整数")
        if self.width % 2 or self.height % 2 or self.width * 9 != self.height * 16:
            raise ValueError("v0.1 仅支持偶数尺寸的 16:9 输出；竖屏需重新设计")
        if not 0 < self.duration <= 600 or abs(self.duration*self.fps-round(self.duration*self.fps)) > 1e-6:
            raise ValueError("时长须在 0–600 秒内，且时长×fps 为整数")
        self.n = round(self.duration*self.fps)
        if not 0 <= out["crf"] <= 51:
            raise ValueError("CRF 必须为 0–51")
        for color in c["palette"].values(): ImageColor.getrgb(color)
        self.tl = c["timeline"]
        def span(s):
            if len(s) != 2 or not 0 <= s[0] < s[1] <= self.duration:
                raise ValueError(f"非法时间区间：{s}")
        for key in ["plate_in", "plate_out", "morph_in", "morph_out", "line_out", "line_in"]:
            span(self.tl[key])
        if max(self.tl[k][1] for k in ["plate_in", "morph_in", "line_out"]) > min(self.tl[k][0] for k in ["plate_out", "morph_out", "line_in"]):
            raise ValueError("进入空间与返回平面的阶段不能交叉")
        camera = self.tl["camera"]
        times = [k["time"] for k in camera]
        if times[0] != 0 or times[-1] != self.duration or any(a >= b for a,b in zip(times,times[1:])):
            raise ValueError("镜头关键帧须严格递增，覆盖 0 到 duration")
        for k in camera:
            s, x, y = k["view"]
            if s < 1 or x-W/(2*s) < -.01 or y-H/(2*s) < -.01 or x+W/(2*s) > W+.01 or y+H/(2*s) > H+.01:
                raise ValueError(f"镜头露出场景边缘：{k}")
        scene = c["scene"]
        a,b = scene["flat_path"],scene["path"]
        if len(a) != len(b) or len(a) < 4:
            raise ValueError("flat_path 与 path 须同样长，且至少 4 个点")
        relation = scene.get("relation", "bottleneck")
        if relation not in ["bottleneck", "loop"]:
            raise ValueError("scene.relation 仅支持 bottleneck / loop")
        if relation == "bottleneck" and not 1 <= scene["bottleneck_index"] <= len(a)-2:
            raise ValueError("bottleneck_index 必须位于路径内部")
        for p in a+b:
            if len(p)!=2 or not 0<=p[0]<=W or not 0<=p[1]<=H:
                raise ValueError(f"路径点超出设计坐标：{p}")
        ids = [o["id"] for o in scene["objects"]]
        if len(ids)!=len(set(ids)):
            raise ValueError("对象 id 重复")
        if relation == "loop":
            if a[0] != a[-1] or b[0] != b[-1]:
                raise ValueError("loop 的两条路径必须首尾闭合")
            token = scene["token"]
            if token["object"] not in ids:
                raise ValueError("token 引用未知对象")
            obj = next(o for o in scene["objects"] if o["id"] == token["object"])
            motion = obj["motion"]
            times = [k["time"] for k in motion]
            if times[0] != 0 or times[-1] != self.duration or any(x >= y for x,y in zip(times,times[1:])):
                raise ValueError("对象运动关键帧须严格递增，覆盖完整片长")
            if len(token["size"]) != 2 or min(token["size"]) <= 0:
                raise ValueError("token.size 须为两个正数")
            for k in motion:
                if len(k["xy"]) != 2 or not 0 <= k["xy"][0] <= W or not 0 <= k["xy"][1] <= H:
                    raise ValueError("对象运动坐标超界")
            states = token["states"]
            st = [k["time"] for k in states]
            if not st or st[0] != 0 or st[-1] >= self.duration or any(x >= y for x,y in zip(st,st[1:])):
                raise ValueError("token.states 须从 0 开始且时间严格递增")
            for state in states: ImageColor.getrgb(c["palette"].get(state["color"],state["color"]))
        if len({t["id"] for t in c["texts"]}) != len(c["texts"]):
            raise ValueError("文本 id 重复")
        for text in c["texts"]:
            span(text["at"])
            fi,fo = text.get("fade", [0,0])
            if min(fi,fo)<0 or fi+fo > text["at"][1]-text["at"][0]:
                raise ValueError(f"文字淡入淡出超出区间：{text['id']}")
            if text["font"] not in c["fonts"] or text["size"] <= 0:
                raise ValueError(f"字体或字号错误：{text['id']}")
            if ("xy" in text) == ("object" in text):
                raise ValueError(f"文字须指定 xy 或 object 其中之一：{text['id']}")
            if "object" in text and text["object"] not in ids:
                raise ValueError(f"文字引用未知对象：{text['id']}")
        e = scene["surface"]
        if e["cycle_seconds"] <= 0 or not 0 <= e["strength"] <= 1:
            raise ValueError("surface 周期须为正数，strength 须在 0–1")
        if c["audio"]["mode"] not in ["file","none"]:
            raise ValueError("audio.mode 仅支持 file / none")
        if c["audio"]["mode"] == "file":
            self.asset(c["audio"]["file"])
            if not 0 <= c["audio"]["volume"] <= 4:
                raise ValueError("音量须在 0–4；过高增益仍须听审")
            if min(c["audio"]["fade_in"],c["audio"]["fade_out"]) < 0 or c["audio"]["fade_in"]+c["audio"]["fade_out"] > self.duration:
                raise ValueError("音频淡入淡出时间超出片长")
        if not 0 <= c["qa"]["safe_margin"] < H/2:
            raise ValueError("safe_margin 错误")
        if not c["qa"]["sample_times"] or any(not 0 <= t < self.duration for t in c["qa"]["sample_times"]):
            raise ValueError("qa.sample_times 须非空且全部位于片长内")

    def color(self, key):
        return ImageColor.getrgb(self.c["palette"].get(key,key))

    def draw_shape(self, im, shape, mask=False):
        d = ImageDraw.Draw(im)
        kind = shape["type"]
        fill = 255 if mask else self.color(shape["fill"])
        if kind == "polygon": d.polygon(shape["points"], fill=fill)
        elif kind == "ellipse": d.ellipse(shape["box"],fill=fill)
        elif kind == "rectangle": d.rounded_rectangle(shape["box"],radius=shape.get("radius",0),fill=fill)
        elif kind == "image" and not mask:
            asset = Image.open(self.asset(shape["file"])).convert("RGBA")
            x,y,w,h = shape["xywh"]
            asset = asset.resize((round(w),round(h)),Image.Resampling.LANCZOS)
            im.paste(asset,(round(x),round(y)),asset)
        else: raise ValueError(f"未知图形类型：{kind}")

    def _make_base(self):
        scene = self.c["scene"]
        if scene["plate"]:
            im = Image.open(self.asset(scene["plate"])).convert("RGB").resize((W,H),Image.Resampling.LANCZOS)
        else: im = Image.new("RGB", (W,H),self.color("paper"))
        for obj in scene["objects"]:
            for shape in obj.get("shapes",[]): self.draw_shape(im,shape)
        return im

    def _make_mask(self):
        e = self.c["scene"]["surface"]
        im = Image.new("L",(W,H))
        for shape in e["regions"]: self.draw_shape(im,shape,mask=True)
        mask = np.asarray(im,dtype=np.float32)/255
        if e.get("cyan_only",False):
            rgb = np.asarray(self.base,dtype=np.float32)
            mask *= np.clip((rgb[:,:,2]-rgb[:,:,0]-9)/42,0,1)*np.clip((rgb[:,:,1]-rgb[:,:,0]-8)/35,0,1)
        return mask

    def _check_glyphs(self):
        for text in self.c["texts"]:
            cmap = self.fonts[text["font"]][2]
            missing = sorted({ch for ch in text["text"] if not ch.isspace() and ord(ch) not in cmap})
            if missing: raise ValueError(f"字体缺字 {text['id']}：{''.join(missing)}")

    def camera(self,t):
        ks = self.tl["camera"]
        for a,b in zip(ks,ks[1:]):
            if t <= b["time"]:
                return mix(a["view"],b["view"],smooth((t-a["time"])/(b["time"]-a["time"])))
        return np.asarray(ks[-1]["view"])

    @staticmethod
    def project(pt,cam):
        s,cx,cy = cam
        return np.array([(pt[0]-cx)*s+W/2,(pt[1]-cy)*s+H/2])

    @lru_cache(maxsize=256)
    def text_tile(self, text, font, size, color):
        p,i,_ = self.fonts[font]
        f = ImageFont.truetype(str(p),round(size*2),index=i)
        box = f.getbbox(text)
        tile = Image.new("RGBA",(max(1,box[2]-box[0])+16,max(1,box[3]-box[1])+16))
        ImageDraw.Draw(tile).text((8-box[0],8-box[1]),text,font=f,fill=color)
        return tile.resize((max(1,round(tile.width/2)),max(1,round(tile.height/2))),Image.Resampling.LANCZOS)

    def text_layout(self,text,t):
        tile = self.text_tile(text["text"],text["font"],text["size"],self.color(text["color"]))
        anchor = None
        if "object" in text:
            anchor = self.project(self.object_anchor(text["object"],t),self.camera(t))
            xy = anchor+text["offset"]
        else: xy = text["xy"]
        x,y = map(round,xy)
        margin = self.c["qa"]["safe_margin"]
        if text.get("clamp",False):
            x = max(margin,min(x,W-margin-tile.width))
            y = max(margin,min(y,H-margin-tile.height))
        bounds = [x,y,x+tile.width,y+tile.height]
        safe = min(x,y,W-bounds[2],H-bounds[3])
        if safe < margin:
            raise ValueError(f"文字超出安全区：{text['id']}，{t:.3f}s，边界 {bounds}；请缩短文案或调整字号/位置")
        if anchor is not None and not (0<=anchor[0]<=W and 0<=anchor[1]<=H):
            raise ValueError(f"标注对象已离开画面：{text['id']}，{t:.3f}s")
        self.bounds_count += 1
        self.min_margin = min(self.min_margin,safe)
        return tile,x,y,anchor

    def object_anchor(self, name, t):
        obj = self.objects[name]
        motion = obj.get("motion")
        if not motion: return np.asarray(obj["anchor"])
        for a,b in zip(motion,motion[1:]):
            if t <= b["time"]:
                return mix(a["xy"],b["xy"],progress(t,[a["time"],b["time"]]))
        return np.asarray(motion[-1]["xy"])

    def token_state(self,t):
        return next(s for s in reversed(self.c["scene"]["token"]["states"]) if s["time"] <= t)

    def preflight(self):
        self.bounds_count, self.min_margin = 0,float("inf")
        for n in range(self.n):
            t = n/self.fps
            s,cx,cy = self.camera(t)
            if cx-W/(2*s)<-.01 or cy-H/(2*s)<-.01 or cx+W/(2*s)>W+.01 or cy+H/(2*s)>H+.01:
                raise ValueError(f"镜头在 {t:.3f}s 露边")
            if self.c["scene"].get("relation") == "loop":
                token=self.c["scene"]["token"]
                x,y=self.project(self.object_anchor(token["object"],t),self.camera(t))
                w,h=token["size"]
                if min(x-w/2,y-h/2,W-x-w/2,H-y-h/2)<self.c["qa"]["safe_margin"]:
                    raise ValueError(f"运动卡片超出安全区：{t:.3f}s")
            for text in self.c["texts"]:
                if opacity(t,text)>.002:
                    tile,x,y,_=self.text_layout(text,t)
                    if self.c["scene"].get("relation") == "loop" and text.get("object") == self.c["scene"]["token"]["object"]:
                        ax,ay=self.project(self.object_anchor(text["object"],t),self.camera(t))
                        w,h=self.c["scene"]["token"]["size"]
                        if x<ax-w/2+12 or y<ay-h/2+12 or x+tile.width>ax+w/2-12 or y+tile.height>ay+h/2-12:
                            raise ValueError(f"文字超出运动卡片：{text['id']}，{t:.3f}s")
        if not self.bounds_count: raise ValueError("全片没有可见文字")
        return {"frames_checked":self.n,"text_instances_checked":self.bounds_count,"minimum_text_margin_design_px":self.min_margin,"glyph_coverage_passed":True}

    @lru_cache(maxsize=12)
    def surface(self,phase,phases):
        e = self.c["scene"]["surface"]
        if not len(self.ay) or not e["strength"]: return self.base
        p = phase/phases*math.tau
        ay,ax = self.ay,self.ax
        xx = np.clip(ax+np.sin(ay*.046+ax*.017-p)*1.35,0,W-2)
        yy = np.clip(ay+np.sin(ax*.039-ay*.021+p)*.75,0,H-2)
        xi,yi = xx.astype(int),yy.astype(int)
        fx,fy = (xx-xi)[:,None],(yy-yi)[:,None]
        arr = self.base_array
        sample = arr[yi,xi]*(1-fx)*(1-fy)+arr[yi,xi+1]*fx*(1-fy)+arr[yi+1,xi]*(1-fx)*fy+arr[yi+1,xi+1]*fx*fy
        a = self.mask[ay,ax,None]*e["strength"]
        out = arr.copy()
        out[ay,ax] = np.clip(arr[ay,ax]*(1-a)+sample*a,0,255).astype("uint8")
        im = Image.fromarray(out)
        lay = Image.new("RGBA",(W,H));d = ImageDraw.Draw(lay)
        for ripple in e.get("ripples",[]):
            x,y = ripple["center"]
            for k in range(3):
                q = (phase/phases+k/3)%1;r = 12+q*ripple["radius"]
                d.ellipse((x-r,y-r*.24,x+r,y+r*.24),outline=(234,255,255,round(65*(1-q))),width=1)
        lay.putalpha(Image.fromarray((np.asarray(lay.getchannel("A"))*self.mask).astype("uint8")))
        im.paste(lay,(0,0),lay)
        return im

    def trace(self,im,points,alpha,t):
        if alpha<=.002: return
        lay = Image.new("RGBA",(W,H));d = ImageDraw.Draw(lay)
        scene = self.c["scene"];k=scene["bottleneck_index"];width=scene["line_width"]
        pts = [tuple(p) for p in points]
        a = tuple(mix(points[k-1],points[k],.66));b=tuple(mix(points[k],points[k+1],.34))
        def curve(vertices):
            vs=np.array([vertices[0]]+vertices+[vertices[-1]]);out=[]
            for j in range(1,len(vs)-2):
                a,b,c,e=vs[j-1:j+3]
                for u in np.linspace(0,1,12):out.append(tuple(.5*(2*b+(-a+c)*u+(2*a-5*b+4*c-e)*u*u+(-a+3*b-3*c+e)*u*u*u)))
            return out
        d.line(curve(pts[:k]+[a]),fill=(*self.color("flow"),round(255*alpha)),width=width)
        d.line(curve([b]+pts[k+1:]),fill=(*self.color("flow"),round(255*alpha)),width=max(2,width//2))
        d.line([a,pts[k],b],fill=(*self.color("accent"),round(255*alpha)),width=5)
        if t<self.tl["morph_in"][0] or t>=self.tl["morph_out"][1]:
            x,y=pts[k]
            for off in [-22,22]:d.line((x-45,y+off,x+45,y+off),fill=(*self.color("accent"),round(240*alpha)),width=2)
        for j in range(5):
            u=(t*.21+j/5)%1*(len(pts)-1);i=min(len(pts)-2,int(u));x,y=mix(points[i],points[i+1],u-i)
            d.ellipse((x-3,y-3,x+3,y+3),fill=(237,255,255,round(220*alpha)))
        im.paste(lay,(0,0),lay)

    def loop_layer(self,im,t,cam):
        """A directed closed relation and one persistent, stateful card.

        Card geometry stays in screen pixels, like its typography. Object motion
        uses world coordinates. No implicit velocity or accumulated frame state.
        """
        scene=self.c["scene"]
        flat=np.asarray(scene["flat_path"])
        spatial=np.array([self.project(p,cam) for p in scene["path"]])
        blend=progress(t,self.tl["morph_in"])*(1-progress(t,self.tl["morph_out"]))
        pts=mix(flat,spatial,blend)
        lay=Image.new("RGBA",(W,H));d=ImageDraw.Draw(lay)
        color=self.color("flow")
        d.line([tuple(p) for p in pts],fill=(*color,round(65+100*blend)),width=scene["line_width"],joint="curve")
        for a,b in zip(pts,pts[1:]):
            delta=b-a;length=float(np.linalg.norm(delta))
            if length<60: continue
            direction=delta/length;normal=np.array([-direction[1],direction[0]])
            tip=mix(a,b,.56)
            d.polygon([tuple(tip+direction*11),tuple(tip-direction*9+normal*7),tuple(tip-direction*9-normal*7)],fill=(*color,round(65+155*blend)))
        im.paste(lay,(0,0),lay)
        token=scene["token"];x,y=self.project(self.object_anchor(token["object"],t),cam)
        w,h=token["size"];box=(round(x-w/2),round(y-h/2),round(x+w/2),round(y+h/2))
        shadow=Image.new("RGBA",(W,H));sd=ImageDraw.Draw(shadow)
        sd.rounded_rectangle((box[0]+4,box[1]+18,box[2]+4,box[3]+18),radius=18,fill=(29,47,61,38))
        shadow=shadow.filter(ImageFilter.GaussianBlur(16));im.paste(shadow,(0,0),shadow)
        d=ImageDraw.Draw(im)
        state=self.token_state(t);accent=self.color(state["color"])
        d.rounded_rectangle(box,radius=18,fill=(255,255,255),outline=(209,219,223),width=2)
        d.rounded_rectangle((box[0]+20,box[1]+22,box[0]+26,box[3]-22),radius=3,fill=accent)
        d.ellipse((box[2]-38,box[1]+22,box[2]-26,box[1]+34),fill=accent)

    def frame(self,n):
        t=n/self.fps;cam=self.camera(t);s,cx,cy=cam
        white=Image.new("RGB",(W,H),self.color("paper"))
        vis=progress(t,self.tl["plate_in"])*(1-progress(t,self.tl["plate_out"]))
        if vis>.001:
            phases=max(1,round(self.c["scene"]["surface"]["cycle_seconds"]*self.fps))
            im=self.surface(n%phases,phases).transform((W,H),Image.Transform.AFFINE,(1/s,0,cx-W/(2*s),0,1/s,cy-H/(2*s)),Image.Resampling.BICUBIC)
            im=Image.blend(white,im,vis)
        else: im=white
        flat=np.array(self.c["scene"]["flat_path"])
        spatial=np.array([self.project(p,cam) for p in self.c["scene"]["path"]])
        if self.c["scene"].get("relation") == "loop":
            self.loop_layer(im,t,cam)
        elif t<self.tl["line_out"][1]:
            self.trace(im,mix(flat,spatial,progress(t,self.tl["morph_in"])),1-progress(t,self.tl["line_out"]),t)
        if self.c["scene"].get("relation") != "loop" and t>=self.tl["line_in"][0]:
            self.trace(im,mix(spatial,flat,progress(t,self.tl["morph_out"])),progress(t,self.tl["line_in"]),t)
        for text in self.c["texts"]:
            a=opacity(t,text)
            if a<=.002: continue
            tile,x,y,anchor=self.text_layout(text,t)
            if text.get("backing",False):
                lay=Image.new("RGBA",(W,H));d=ImageDraw.Draw(lay)
                d.rounded_rectangle((x-8,y-8,x+tile.width+8,y+tile.height+8),radius=4,fill=(*self.color("paper"),round(220*a)))
                im.paste(lay,(0,0),lay)
            if anchor is not None and text.get("leader",True):
                lay=Image.new("RGBA",(W,H));d=ImageDraw.Draw(lay)
                end=(x+5,y+tile.height+10)
                d.line([end,(end[0],end[1]+15),tuple(anchor)],fill=(*self.color(text["color"]),round(210*a)),width=2)
                px,py=anchor;d.ellipse((px-4,py-4,px+4,py+4),fill=(*self.color(text["color"]),round(240*a)))
                im.paste(lay,(0,0),lay)
            tile=tile.copy();tile.putalpha(tile.getchannel("A").point(lambda v:round(v*a)))
            im.paste(tile,(x,y),tile)
        return im.resize((self.width,self.height),Image.Resampling.LANCZOS) if (self.width,self.height)!=(W,H) else im


def contact(frames,path):
    sheet=Image.new("RGB",(1280,math.ceil(len(frames)/2)*388),"white")
    for i,(t,im) in enumerate(frames):
        x=(i%2)*640;y=(i//2)*388
        sheet.paste(im.resize((640,360),Image.Resampling.LANCZOS),(x,y+28))
        ImageDraw.Draw(sheet).text((x+10,y+6),f"{t:.3f}s",fill="black")
    sheet.save(path)


def tools_ready():
    for name in ["ffmpeg","ffprobe"]:
        if not shutil.which(name): raise ValueError(f"缺少 {name}：请先安装 FFmpeg 并加入 PATH")


def render(project,out):
    tools_ready()
    if any(out.iterdir()): raise ValueError("渲染输出目录非空；请换一个新目录，避免覆盖证据")
    preflight=project.preflight()
    dump(out/"config.resolved.json",project.c)
    audio=project.c["audio"]
    tmp=out/"video.partial.mp4"
    cmd=["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{project.width}x{project.height}","-r",str(project.fps),"-i","-"]
    if audio["mode"]=="file":
        cmd += ["-stream_loop","-1","-i",str(project.asset(audio["file"])),"-map","0:v","-map","1:a","-af",f"volume={audio['volume']},afade=t=in:d={audio['fade_in']},afade=t=out:st={project.duration-audio['fade_out']}:d={audio['fade_out']}","-c:a","aac","-b:a","192k"]
    else:cmd += ["-an"]
    cmd += ["-t",str(project.duration),"-c:v","libx264","-preset","medium","-crf",str(project.c["output"]["crf"]),"-pix_fmt","yuv420p","-movflags","+faststart",str(tmp)]
    with (out/"render.log").open("w") as log:
        p=subprocess.Popen(cmd,stdin=subprocess.PIPE,stderr=log)
        try:
            for n in range(project.n):
                p.stdin.write(project.frame(n).tobytes())
                if n%(project.fps*2)==0:print(f"{n}/{project.n}",flush=True)
            p.stdin.close()
            if p.wait():raise ValueError("FFmpeg 失败，见 render.log")
        except BaseException:
            p.kill();p.wait()
            if p.stdin: p.stdin.close()
            tmp.unlink(missing_ok=True)
            raise
    tmp.rename(out/"video.mp4")
    manifest={"template_version":VERSION,"config_sha256":sha(project.config_path),"video_sha256":sha(out/"video.mp4"),"engine_sha256":sha(__file__),"requirements_sha256":sha(Path(__file__).with_name("requirements.txt")),"assets":project.assets,"preflight":preflight,"expected":{"frames":project.n,"fps":project.fps,"duration":project.duration,"width":project.width,"height":project.height,"audio":audio["mode"]!="none"},"environment":{"python":sys.version,"platform":platform.platform(),"pillow":PIL.__version__,"numpy":np.__version__,"ffmpeg":subprocess.check_output(["ffmpeg","-version"],text=True).splitlines()[0]},"limits":["2.5D，非三维/流体模拟","自动检查不等于用户视觉或听觉验收"]}
    manifest["snapshot_sha256"] = sha(out/"config.resolved.json")
    dump(out/"render-report.json",manifest)
    print(out/"video.mp4",flush=True)


def verify(out):
    tools_ready()
    report=json.loads((out/"render-report.json").read_text(encoding="utf-8"));e=report["expected"];video=out/"video.mp4"
    if sha(video)!=report["video_sha256"]:raise ValueError("视频指纹与渲染记录不一致")
    if sha(out/"config.resolved.json")!=report["snapshot_sha256"]:raise ValueError("配置快照指纹与渲染记录不一致")
    probe=json.loads(subprocess.check_output(["ffprobe","-v","error","-count_frames","-show_streams","-show_format","-of","json",str(video)],text=True))
    dump(out/"media-probe.json",probe)
    v=next(s for s in probe["streams"] if s["codec_type"]=="video");a=[s for s in probe["streams"] if s["codec_type"]=="audio"]
    num,den=map(int,v["avg_frame_rate"].split("/"))
    checks={"frame_count":int(v["nb_read_frames"])==e["frames"],"dimensions":[v["width"],v["height"]]==[e["width"],e["height"]],"fps":abs(num/den-e["fps"])<1e-6,"duration":abs(float(v["duration"])-e["duration"])<1/e["fps"],"audio_presence":bool(a)==e["audio"],"audio_duration":not a or abs(float(a[0]["duration"])-e["duration"])<.1}
    decode=subprocess.run(["ffmpeg","-v","error","-i",str(video),"-f","null","-"],capture_output=True,text=True)
    checks["full_decode"]=decode.returncode==0 and not decode.stderr.strip()
    cfg=json.loads((out/"config.resolved.json").read_text(encoding="utf-8"))
    times=cfg["qa"]["sample_times"]
    frames=[];folder=out/"decoded-frames";folder.mkdir(exist_ok=True)
    for i,t in enumerate(times):
        if not 0<=t<e["duration"]:raise ValueError("qa.sample_times 超出片长")
        path=folder/f"frame-{i:02d}.png"
        subprocess.run(["ffmpeg","-y","-v","error","-ss",str(t),"-i",str(video),"-frames:v","1",str(path)],check=True)
        frames.append((t,Image.open(path).convert("RGB")))
    contact(frames,out/"decoded-contact.jpg")
    result={"passed":all(checks.values()),"checks":checks,"video_sha256":sha(video),"decoded_sample_times":times,"scope":"完整解码、帧数/尺寸/时长/音轨核对，抽样帧供人工审看；不自动判定隐喻成立或听感合格"}
    dump(out/"verification.json",result)
    print(json.dumps(result,ensure_ascii=False,indent=2))
    if not result["passed"]:raise ValueError("成片检查未通过")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command",choices=["check","preview","render","verify"])
    parser.add_argument("--config",type=Path,help="相对路径基于此 JSON 所在目录")
    parser.add_argument("--out",type=Path,default=Path("output"))
    args=parser.parse_args();out=args.out.resolve()
    try:
        if args.command=="verify":verify(out);return
        if args.config is None:parser.error("check/preview/render 需要 --config")
        p=Project(args.config)
        if args.command=="check":print(json.dumps(p.preflight(),ensure_ascii=False,indent=2));return
        out.mkdir(parents=True,exist_ok=True)
        if args.command=="render":render(p,out)
        else:
            p.preflight();frames=[]
            for i,t in enumerate(p.c["qa"]["sample_times"]):
                if not 0<=t<p.duration:raise ValueError("qa.sample_times 超出片长")
                im=p.frame(round(t*p.fps));im.save(out/f"preview-{i:02d}.png");frames.append((t,im))
            contact(frames,out/"preview-contact.jpg")
            print(out/"preview-contact.jpg")
    except (ValueError,KeyError,TypeError,IndexError,OSError) as exc:
        print(f"错误：{exc}",file=sys.stderr);sys.exit(2)


if __name__=="__main__":main()
