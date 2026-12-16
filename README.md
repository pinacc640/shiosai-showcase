# 潮騒 · SHIOSAI

沿着日本海边街道缓缓前行。电线、晾衣、绿植与房屋之间，鳐鱼像穿过海流一样游过天空。

借助 AI 制作的程序化短片，本仓库展示 **V12** 最终成片及对应源码。

[在线观看](https://pinacc640.github.io/shiosai-showcase/) · [下载完整成片](https://github.com/pinacc640/shiosai-showcase/releases/download/v12.0.0/Shiosai_v12.mp4) · [源码与素材](source/)

![潮騒](assets/cover.jpg)

## 成片截图

![画面一](assets/scene-1.jpg)

![画面二](assets/scene-2.jpg)

![画面三](assets/scene-3.jpg)

所有展示图直接截取自本次发布的成片。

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
