[app]
title = Crossroads
package.name = crossroads
package.domain = org.example
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,ttf,mp3,ogg,wav
version = 0.2
requirements = hostpython3==3.11.5,python3==3.11.5,kivy==2.3.0,certifi
orientation = portrait
fullscreen = 1
android.api = 33
android.minapi = 21
android.ndk = 25b
android.archs = arm64-v8a, armeabi-v7a
android.accept_sdk_license = True
android.permissions = INTERNET
p4a.branch = v2024.01.21

[buildozer]
log_level = 2
warn_on_root = 1
