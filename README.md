# 枯木逢春 · Gesture Bloom

用 Blender 和 Codex 给实拍视频加上手势开花特效。指尖扫过，枯枝上的梅花依次绽放。手离开后，花可以沿枝干铺开。

![Blender 渲染的枯枝与粉色梅花](assets/preview.jpg)

## 在 Codex 里使用

1. 下载仓库 ZIP，解压后把包含 `SKILL.md` 的目录命名为 `gesture-bloom`，放在 `~/.codex/skills/` 下。如果已设置 `CODEX_HOME`，使用其下的 `skills` 目录。
2. 安装 Blender 4.2 和 Python 3.10 或更新版本。在技能目录运行 `python -m pip install -r requirements.txt`。若 Blender 不在 PATH 中，可把环境变量 `BLENDER_BIN` 指向可执行文件。
3. 重启 Codex，打开一个空项目并附上实拍视频，试试下面的指令。

> 用 $gesture-bloom 把梅花放在笔记本键盘上。手指划到哪里，哪里的花就开。收手后从左往右开满整根枝条，每步让我看过再继续。

技能自带[白底枯枝图](assets/branch.png)，可以离线建模。也可以提供一张完整、横向、无分叉的白底枝干图。另行使用 Anbalu 生成参考图时，需要自行配置工具和密钥。

## 只做三维模型

从仓库根目录依次运行下列命令。每个命令只做一个阶段，工程与预览保存在 `demo/outputs`，中间文件保存在 `demo/work`。再次制作时换用新的项目目录。

```sh
python scripts/run.py reference demo
python scripts/run.py branch demo
python scripts/run.py flower demo
python scripts/run.py scatter demo
```

## 按实拍动作制作动画

固定机位、清晰的手指轮廓和一小段无人遮挡的背景有助于合成。根据视频标定指尖轨迹和枝干位置，按[动作配置说明](references/motion.md)准备两个 JSON 文件。

```sh
python scripts/run.py motion demo --config motion.json
python scripts/run.py composite demo --config scene.json
```

动画采用几何节点控制花朵实例的缩放。合成脚本使用给定的位置关键帧，手指经过花朵前方时需提供逐帧前景遮罩。明显的透视变化需要在 Blender 中另做相机跟踪。详细步骤见 [SKILL.md](SKILL.md)。
