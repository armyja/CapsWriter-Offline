# Windows x64 便携版

## 用途和原因

从自己的 Fork 构建可解压运行的 Windows 版。Windows 构建机上的上游 PyInstaller 配置能生成两个 EXE，但解压运行后，模型进程在导入 ONNX Runtime 时遇到 Windows DLL 初始化错误。DirectML 和 CPU 两种冻结包都复现了这个问题。便携包保留正常启动的 CPython 解释器和项目依赖，使用两个 CMD 脚本启动上游的客户端和服务端。

## 构建

在 Windows x64 上从仓库根目录运行。先用 `uv` 安装项目要求的 Python 3.14 与锁文件中的依赖。使用一个尚不存在的 ZIP 路径。

```powershell
uv python install 3.14
uv sync --frozen --python 3.14
.venv\Scripts\python.exe scripts\package-windows-portable.py CapsWriter-Offline-Windows-x64.zip
```

打包脚本读取 Git 跟踪的工程文件，复制虚拟环境的依赖及其基础解释器。解压后用包内的解释器启动，Windows 用户无需另外安装 Python。

## 使用

1. 解压 ZIP。下载 [Sensevoice-Small-ONNX.zip](https://github.com/HaujetZhao/CapsWriter-Offline/releases/download/models/Sensevoice-Small-ONNX.zip)，将其中包含 ONNX 文件的 `Sensevoice-Small-ONNX` 文件夹放到 `models/SenseVoice-Small/`。
2. 在包内的 `config_server.py` 将 `model_type` 设置为 `'sensevoice'`。只在本机使用时，将 `addr` 设为 `'127.0.0.1'`。
3. 启动 `start_server.cmd`，然后启动 `start_client.cmd`。键盘听写用 CapsLock。文件转录需要 Windows PATH 中有 FFmpeg 和 FFprobe，可把音频文件拖到 `start_client.cmd`。

如需其他模型，见[上游模型下载页](https://github.com/HaujetZhao/CapsWriter-Offline/releases/tag/models)。

## 验证方式

从 ZIP 解压到独立目录，由服务端在回环地址监听。用客户端文件模式转录一段英文 WAV，检查同目录生成的 TXT。测试使用 SenseVoice-Small 的 CPU 推理。
