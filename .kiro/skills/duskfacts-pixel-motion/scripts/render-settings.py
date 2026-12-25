"""Run after loading the .blend and before selecting output and frame range."""
import bpy
sc = bpy.context.scene
r = sc.render
r.resolution_percentage = 100
r.resolution_x, r.resolution_y = 360, 640
r.pixel_aspect_x = r.pixel_aspect_y = 1
r.fps, r.fps_base = 30, 1.0
sc.frame_start, sc.frame_end, sc.frame_step = 1, 1350, 1
r.image_settings.file_format = 'PNG'
r.image_settings.color_mode = 'RGB'
r.image_settings.color_depth = '8'
r.film_transparent = False
r.use_file_extension = True
r.use_border = False
if hasattr(r, 'use_motion_blur'):
    r.use_motion_blur = False
# Keep the artist's chosen color management, lighting and render engine.
