import taichi as ti
from config import *

vec3 = ti.types.vector(3, ti.f32)

# 光线结构体
@ti.dataclass
class Ray:
    origin: vec3
    dir: vec3

# 交点结构体（整合t、材质ID、坐标、法线，规避传参类型bug）
@ti.dataclass
class Hit:
    t: ti.f32
    mat_id: ti.i32
    p: vec3
    n: vec3

# 球体求交函数
@ti.func
def intersect_sphere(ray: Ray, center: vec3, r: ti.f32) -> ti.f32:
    INF = ti.f32(INF_VAL)
    oc = ray.origin - center
    a = ray.dir.dot(ray.dir)
    b = 2.0 * oc.dot(ray.dir)
    c = oc.dot(oc) - r * r
    disc = b*b - 4*a*c
    res_t = INF
    if disc >= 0:
        sqrt_d = ti.sqrt(disc)
        t1 = (-b - sqrt_d) / (2*a)
        t2 = (-b + sqrt_d) / (2*a)
        if t1 > EPS:
            res_t = t1
        elif t2 > EPS:
            res_t = t2
    return res_t

# 无限平面求交（地面）
@ti.func
def intersect_plane(ray: Ray, plane_y: ti.f32) -> ti.f32:
    INF = ti.f32(INF_VAL)
    res_t = INF
    dn = ray.dir.y
    if ti.abs(dn) > 1e-6:
        t = (plane_y - ray.origin.y) / dn
        if t > EPS:
            res_t = t
    return res_t

# 场景整体求交，直接返回Hit结构体，无需外部临时场
@ti.func
def scene_intersect(ray: Ray) -> Hit:
    INF = ti.f32(INF_VAL)
    min_t = INF
    mat_id = -1
    hit_p = ti.Vector([0.0,0.0,0.0])
    hit_n = ti.Vector([0.0,0.0,0.0])

    # 先判断两个球体
    t_red = intersect_sphere(ray, RED_SPHERE_C, RED_SPHERE_R)
    if t_red < min_t and t_red > EPS:
        min_t = t_red
        mat_id = MAT_RED_DIFF
    t_mirror = intersect_sphere(ray, MIRROR_SPHERE_C, MIRROR_SPHERE_R)
    if t_mirror < min_t and t_mirror > EPS:
        min_t = t_mirror
        mat_id = MAT_MIRROR
    # 最后判断地面
    t_plane = intersect_plane(ray, GROUND_Y)
    if t_plane < min_t and t_plane > EPS:
        min_t = t_plane
        mat_id = MAT_GROUND

    # 计算交点与法线
    if min_t < INF:
        hit_p = ray.origin + ray.dir * min_t
        if mat_id == MAT_GROUND:
            hit_n = ti.Vector([0.0, 1.0, 0.0])
        elif mat_id == MAT_RED_DIFF:
            hit_n = (hit_p - RED_SPHERE_C).normalized()
        elif mat_id == MAT_MIRROR:
            hit_n = (hit_p - MIRROR_SPHERE_C).normalized()
    return Hit(t=min_t, mat_id=mat_id, p=hit_p, n=hit_n)

# 阴影射线遮挡判断
@ti.func
def shadow_ray_occluded(orig: vec3, target_light: vec3) -> ti.i32:
    occlude = 0
    L = (target_light - orig).normalized()
    shadow_ray = Ray(origin=orig, dir=L)
    hit = scene_intersect(shadow_ray)
    dist_light = (target_light - orig).norm()
    if hit.t > EPS and hit.t < dist_light - EPS:
        occlude = 1
    return occlude

# Phong光照着色
@ti.func
def phong_shade(hit_p: vec3, N: vec3, obj_col: vec3, light_pos: vec3) -> vec3:
    L = (light_pos - hit_p).normalized()
    V = (CAM_POS - hit_p).normalized()
    N = N.normalized()
    R = (2 * N.dot(L) * N - L).normalized()

    amb = KA * LIGHT_COLOR * obj_col
    dot_nl = ti.max(0.0, N.dot(L))
    diff = KD * dot_nl * LIGHT_COLOR * obj_col
    dot_rv = ti.max(0.0, R.dot(V))
    spec = KS * (dot_rv ** SHININESS) * LIGHT_COLOR

    shadow_start = hit_p + N * EPS
    is_occ = shadow_ray_occluded(shadow_start, light_pos)
    out_color = ti.Vector([0.0,0.0,0.0])
    if is_occ == 1:
        shadow_bright = amb + diff * 0.25
        out_color = ti.math.clamp(shadow_bright, 0.0, 1.0)
    else:
        total = amb + diff + spec
        out_color = ti.math.clamp(total, 0.0, 1.0)
    return out_color

# 获取物体材质颜色（修复棋盘坐标笔误）
@ti.func
def get_material_color(mat_id: ti.i32, hit_p: vec3) -> vec3:
    col = ti.Vector([0.0, 0.0, 0.0])
    if mat_id == MAT_GROUND:
        px = ti.f32(hit_p.x)
        pz = ti.f32(hit_p.z)
        x = ti.math.floor(px)
        z = ti.math.floor(pz)
        sum_xz = x + z
        mod_val = ti.math.mod(sum_xz, 2.0)
        if mod_val == 0.0:
            col = ti.Vector([0.1,0.1,0.1])
        else:
            col = ti.Vector([0.9,0.9,0.9])
    elif mat_id == MAT_RED_DIFF:
        col = RED_COLOR
    elif mat_id == MAT_MIRROR:
        col = MIRROR_COLOR
    return col

# 主渲染内核（移除所有临时场参数，无类型警告）
@ti.kernel
def render(
    pixels: ti.template(),
    lx: ti.f32, ly: ti.f32, lz: ti.f32,
    max_bounce: ti.i32
):
    INF = ti.f32(INF_VAL)
    light_pos = ti.Vector([lx, ly, lz])
    for y, x in pixels:
        scale = 12.0
        u = (x / WIDTH - 0.5) * scale
        v = (y / HEIGHT - 0.5) * scale
        ray_dir = ti.Vector([u, v, -5.0]).normalized()
        curr_ray = Ray(origin=CAM_POS, dir=ray_dir)

        throughput = 1.0
        final_color = ti.Vector([0.0,0.0,0.0])

        for bounce in range(max_bounce):
            hit = scene_intersect(curr_ray)
            t_hit = hit.t
            mat_hit = hit.mat_id
            hit_p = hit.p
            hit_n = hit.n
            if t_hit >= INF:
                break

            mat_col = get_material_color(mat_hit, hit_p)

            if mat_hit == MAT_RED_DIFF or mat_hit == MAT_GROUND:
                shade_c = phong_shade(hit_p, hit_n, mat_col, light_pos)
                final_color += shade_c * throughput
                break
            elif mat_hit == MAT_MIRROR:
                new_origin = hit_p + hit_n * EPS
                L_in = -curr_ray.dir.normalized()
                reflect_dir = (2 * hit_n.dot(L_in) * hit_n - L_in).normalized()
                curr_ray = Ray(origin=new_origin, dir=reflect_dir)
                throughput *= REFLECT_ATTENUATE

        pixels[y, x] = final_color