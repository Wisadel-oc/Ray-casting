计算机图形学实验：Whitted-Style 光线追踪（反射、硬阴影、迭代光线弹射）

基于 Taichi 1.7.4 实现完整光线追踪渲染器，实现棋盘地面、漫反射球体、镜面反射球体，支持迭代光线弹射、硬阴影遮蔽、法线偏移解决自相交噪点、光源与最大弹射次数实时 UI 交互.

项目目录结构
Phong/
├── assets/
│   └── demo.gif          # 程序运行交互演示动图
├── src/
│   ├── config.py         # 全局场景、光源、材质、几何常量配置
│   ├── renderer.py       # 光线求交、阴影射线、反射向量、Phong着色、迭代光线追踪内核
│   └── main.py           # GGUI交互窗口、滑块参数绑定、主渲染循环入口
├── .gitignore            # Git忽略缓存、taichi临时文件、环境配置
├── pyproject.toml        # uv 依赖管理配置
├── uv.lock               # uv 依赖锁定文件
└── README.md             # 实验说明文档

运行演示
![程序运行GIF](./assets/demo.gif)

环境依赖
Python 3.13
Taichi 1.7.4
numpy

项目运行方式
终端进入项目 Ray-Casting/src 文件夹；
执行启动命令：python main.py
弹出图形窗口，左侧拖动滑块调节光源与弹射次数，关闭窗口退出程序。