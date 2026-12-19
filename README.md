# 万门之境

球场原版、雷雨版、写实精修及正片工程。

## 使用方法

用 Blender 5.3 打开 `万门之境/正片/工程/万门之境_正片.blend`。原版、雷雨和写实精修各有独立的 `工程/`，含脚本、纹理及相应 `.blend`。后期需 Python 3、NumPy、Clang C++17、Bash、FFmpeg 和 ffprobe。

在 `万门之境/写实精修/` 按 `精修说明.md` 重渲，再运行 `bash 工程/finish.sh`。把生成的 `样片/万门之境_147号门_写实精修.mp4` 复制为 `../正片/工程/147_开场锁定.mp4`，随后按 `正片/制作说明.md` 执行重投影、渲染、混音和剪辑。重渲可能存在采样差异。保留镜头轨迹、门面遮挡表与开场音轨。原制作说明也会提到已省略的审片文件、成片和构图参考图。

## 归档范围

正片合成需先重建写实精修版的 5 秒开场。不含视频、渲染帧序列、日志、虚拟环境、已安装的包和可再生缓存。

## 许可与素材

[MIT 许可](LICENSE)适用于本项目的原创代码。分发代码时请保留版权和许可全文。

场景由建模脚本创建。`工程/storm.cpp` 和 `正片/工程/strata.cpp` 生成云层，`雷雨版/工程/storm_sound.cpp` 与正片混音脚本生成声音。工程、打包的云图和独立音轨未另授 MIT 许可。未附原构图参考图。各版说明中的样片链接仅记录制作时的相对路径。

`vendor/blender/` 中的辅助脚本来自 [Scenario Blender](https://github.com/scenario-labs/skills/tree/main/skills/dcc/blender)，© 2026 Scenario Inc.，随附[原始 MIT 许可](vendor/blender/LICENSE)。
