import taichi as ti
from config import *
from renderer import render

# 初始化Taichi（必须最先执行）
ti.init(arch=ti.cpu)

# 像素输出画布
pixels = ti.Vector.field(3, ti.f32, shape=(HEIGHT, WIDTH))

# UI窗口
window = ti.ui.Window("Whitted 光线追踪 镜面反射+硬阴影", res=(WIDTH, HEIGHT))
canvas = window.get_canvas()
gui = window.get_gui()

# 初始滑块参数
light_x = LIGHT_INIT.x
light_y = LIGHT_INIT.y
light_z = LIGHT_INIT.z
max_bounce = 3

# 渲染主循环
while window.running:
    gui.text("==== 光源控制 ====")
    light_x = gui.slider_float("Light X", light_x, -4.0, 4.0)
    light_y = gui.slider_float("Light Y", light_y, 0.0, 6.0)
    light_z = gui.slider_float("Light Z", light_z, -4.0, 6.0)
    gui.text("==== 光线弹射次数 ====")
    max_bounce = int(gui.slider_float("Max Bounces", float(max_bounce), 1.0, 5.0))

    # 调用渲染内核（无临时场参数）
    render(pixels, light_x, light_y, light_z, max_bounce)
    canvas.set_image(pixels)
    window.show()