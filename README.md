# 潮騒 · SHIOSAI

沿着日本海边街道缓缓前行。电线、晾衣、绿植与房屋之间，鳐鱼像穿过海流一样游过天空。

借助 AI 制作的程序化短片，本仓库保留 **V12** 最终成片及对应源码，并提供实时互动版本。

[进入互动场景](https://pinacc640.github.io/shiosai-showcase/) · [观看原成片](https://pinacc640.github.io/shiosai-showcase/film.html) · [下载完整成片](https://github.com/pinacc640/shiosai-showcase/releases/download/v12.0.0/Shiosai_v12.mp4) · [源码与素材](source/)

## 互动体验

![浏览器实时互动场景](assets/interactive.jpg)

首页将原作品的街道、建筑、植物、晾衣与鳐鱼模型移植到 WebGL 2，可自由探索街巷，并切换海边街道、自动贩卖机、潮风巷口、面向大海四个观察点。鳐鱼与晾衣持续运动，声音可手动开启。

实时版调整了鳐鱼路径、反射与阴影更新频率，画面与原成片存在差异。自由相机未实现建筑碰撞检测，移动时可穿过场景物体，复位或选择景点可回到预设位置。

鼠标拖动调整视角，滚轮或 ＋ / − 缩放，右键拖动平移。WASD 移动、Q / E 升降，空格暂停动画，R 或“复位”返回初始位置。手机支持单指拖动、双指缩放与平移，也可通过景点菜单快速移动。

需要支持 WebGL 2 的现代浏览器，推荐开启硬件加速。深海与街道还需要浮点渲染支持。首次加载需下载网格与贴图，速度取决于网络和设备。性能不足可选择“流畅”画质，街道默认使用流畅画质，可按设备性能切换标准或精细。不支持实时场景时仍可观看原成片。

本地预览可在仓库根目录运行 `python -m http.server 8000`，然后打开 `http://localhost:8000`。网页无需安装前端依赖，`web/` 保存交互代码、着色器与导出资源，`source/` 保留原渲染源码。

上图为浏览器实时截图，下方图片为原成片截图。

![潮騒](assets/cover.jpg)

## 成片截图

![画面一](assets/scene-1.jpg)

![画面二](assets/scene-2.jpg)

![画面三](assets/scene-3.jpg)

本节截图直接截取自本次发布的成片。

## 作品信息

| 项目 | 内容 |
| --- | --- |
| 版本 | V12 |
| 分辨率 | 1920 × 1080 |
| 帧率 | 24 fps |
| 时长 | 120 秒 |
| 制作 | Python、ModernGL、GLSL |

## 源码运行

进入 `source` 目录，安装依赖并生成预览。

```sh
python -m pip install -r requirements.txt
python film.py
```

需要支持 OpenGL 3.3 的显卡及 FFmpeg。完整视频渲染使用以下命令。

```sh
python film.py film
```

源码保留 V12 的建筑、植物、街道与鳐鱼模型。Windows 字体依赖为 YuGothB.ttc，需自行确保已安装。渲染使用 NVIDIA NVENC，生成 silent12.mp4 后，以 master.wav 合成成片。

```sh
ffmpeg -n -i silent12.mp4 -i master.wav -c:v copy -c:a aac -b:a 224k -movflags +faststart Shiosai_v12.mp4
```

发布视频为本地交付文件的原样上传，未重新压缩。本次没有完整重渲染成片。

## 素材与声音

文件中的沥青、灰泥、混凝土贴图及天空 HDRI 按原项目名称保留。Poly Haven 同名素材页面见下方，公开复用前应核对具体素材版本和许可。

- [asphalt_02](https://polyhaven.com/a/asphalt_02)
- [grey_plaster](https://polyhaven.com/a/grey_plaster)
- [concrete_wall_004](https://polyhaven.com/a/concrete_wall_004)
- [kloppenheim_06_puresky](https://polyhaven.com/a/kloppenheim_06_puresky)

`compose.py` 保存程序化配乐与混音代码，基底文件为 `tide.wav`。本次未找到该环境声基底的独立来源说明，因此未为整部作品及全部素材授予统一开源许可。
