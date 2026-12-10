# 窗口园丁 · 非凡之爱（小人桌宠）

把 [buyicxp/window-gardener](https://github.com/buyicxp/window-gardener) 里的小黑猫替换成
Q 版小人：黑色短发、黑墨镜、黑西装、红色里衬长风衣、黑手套、银色麦克风。

![动作预览](preview.png)

## 它会在桌面上做什么

- 吸附在任意窗口的上沿，跟着窗口移动、缩放、最小化
- 沿窗台散步、蹲下照料花朵、拿水壶浇水、抓蝴蝶
- 贴墙攀爬、翻上窗沿、被拎起来甩、摸头会抬墨镜
- 坐在窗沿打盹、躺下睡觉；没窗口时待在任务栏托盘旁

## 运行

直接双击 `dist/窗口园丁-非凡之爱.exe`（单文件，免运行库）。

- 拖动小人可以换窗台
- 右键小人打开设置：小人大小 / 草坪浓密 / 花朵大小 / 重置花朵
- 配置在 `%APPDATA%\窗口园丁\config.ini`

![桌面效果](screenshot.png)

## 目录

```
assets/     程序用的动作帧（按动作名分目录）
src/        main.cpp（已改成从内存数组读图）+ stb_image.h
tools/      person.py（Q 版人物绘制器）、gen_actions.py（生成全部帧）、build.py（打包 exe）
icon.ico    人物图标
preview.png 全部动作预览
dist/       编译好的 exe
```

## 构建

需要 Python 3 + Pillow、MinGW-w64 工具链（g++ / windres / ld）。

```powershell
python tools/gen_actions.py            # 重新生成 assets/ 里的全部动作帧
python tools/build.py D:\tools\w64devkit\w64devkit\bin
```

`build.py` 用 `ld -r -b binary` 把 PNG 嵌进 exe，再用 `UpdateResource` 注入图标，
不依赖 windres，也不会把素材释放到磁盘。

## 动作列表

idle / crawl / climb / tend / water / drop / dangle / hold / fall / rest / sleep /
pet1 / pet2 / ledge / leap / swat / pounce / reach / jump / stalk / tailcan / pee /
swing / flung / wall，共 207 张帧；呼吸 12 帧、走路 12 帧、爬墙 20 帧，帧间做了缓动插值。

## 声明

- 代码基于 buyicxp/window-gardener，MIT License，见 LICENSE。
- 小人形象根据用户提供的照片重绘，仅作个人桌宠使用；公开或商用前请自行确认肖像与照片授权。
- 项目与照片中人物无关联。
