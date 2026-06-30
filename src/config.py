import taichi as ti

# 窗口尺寸
WIDTH = 800
HEIGHT = 800

# 相机参数
CAM_POS = ti.Vector([0.0, 2.2, 8.0])
# 光源初始值
LIGHT_INIT = ti.Vector([2.0, 3.0, 4.0])
LIGHT_COLOR = ti.Vector([1.0, 1.0, 1.0])
# 反射衰减系数
REFLECT_ATTENUATE = 0.8
# 法线偏移，解决Shadow Acne
EPS = 1e-4
# 无穷远数值
INF_VAL = 1e10

# 材质ID
MAT_GROUND = 0
MAT_RED_DIFF = 1
MAT_MIRROR = 2

# 几何体参数
# 地面 y=-1
GROUND_Y = -1.0
# 红球 漫反射
RED_SPHERE_C = ti.Vector([-1.5, 0.0, 0.0])
RED_SPHERE_R = 1.0
RED_COLOR = ti.Vector([0.9, 0.1, 0.1])
# 银镜面球
MIRROR_SPHERE_C = ti.Vector([1.5, 0.0, 0.0])
MIRROR_SPHERE_R = 1.0
MIRROR_COLOR = ti.Vector([1.4, 1.4, 1.4])
SHININESS = 32.0
# Phong 默认参数
KA = 0.5
KD = 1.2
KS = 0.8
REFLECT_ATTENUATE = 0.92
LIGHT_COLOR = ti.Vector([1.3,1.3,1.3])