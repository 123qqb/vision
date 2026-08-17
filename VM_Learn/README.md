# VM-Learn 视觉学习平台

VM-Learn 是使用 Python、PyQt5、OpenCV 开发的节点式机器视觉学习软件。

## Windows 本地运行

```bat
install_and_run.bat
```

## Windows 打包

```bat
build_windows.bat
```

打包结果：`dist\VM-Learn\VM-Learn.exe`

## GitHub Actions

进入仓库的 Actions 页面，运行 Build VM-Learn Windows，构建完成后在
Artifacts 中下载 VM-Learn-Windows-x64。

## 基本操作

1. 从左侧算子库拖动"本地图像"到流程区。
2. 拖动"模板匹配"到流程区。
3. 从上游节点右侧输出端口拖到下游节点左侧输入端口。
4. 选择本地图像节点并设置图片路径。
5. 选择模板匹配节点，框选模板。
6. 点击工具栏运行按钮。
7. 保存方案时使用 JSON 格式。

本项目使用原创工业风界面，不包含第三方软件的商标、图标或专有资源。
