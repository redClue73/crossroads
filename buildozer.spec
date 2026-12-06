[app]
title = Crossroads
package.name = crossroads
package.domain = org.example
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,ttf,mp3,ogg,wav
version = 0.1
requirements = python3,kivy==2.3.0
orientation = portrait
fullscreen = 1
android.api = 33
android.minapi = 21
android.archs = arm64-v8a, armeabi-v7a
android.accept_sdk_license = True

[buildozer]
log_level = 2
warn_on_root = 1
