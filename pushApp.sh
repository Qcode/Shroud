#!/bin/bash

ALI="ZY326F8BG9"
SHIBA="39121FDJH009L2"

echo "COMPILING SHIBA"
./gradlew :app:assembleShibaRelease
echo "COMPILING ALI"
./gradlew :app:assembleAliRelease

adb -s $SHIBA root
adb -s $ALI root
adb -s $SHIBA remount
adb -s $ALI remount

adb -s $SHIBA shell mkdir /system/priv-app/Shroud
made_shiba_dir=$?

adb -s $ALI shell file /system/priv-app/Shroud | egrep 'cannot'
no_ali_dir=$?
if [ $no_ali_dir -eq 0 ]; then
  adb -s $ALI shell mkdir /system/priv-app/Shroud
fi

adb -s $ALI push app/build/outputs/apk/ali/release/app-ali-release.apk /system/priv-app/Shroud
adb -s $SHIBA push app/build/outputs/apk/shiba/release/app-shiba-release.apk /system/priv-app/Shroud

if [ $made_shiba_dir -eq 0 ]; then
  adb -s $SHIBA reboot
fi
if [ $no_ali_dir -eq 0 ]; then
  adb -s $ALI reboot
fi

adb -s $SHIBA wait-for-device
adb -s $SHIBA root
sleep 10
adb -s $SHIBA shell mkdir /sdcard/shroud
adb -s $SHIBA push Audio /sdcard/shroud

adb -s $ALI wait-for-device
adb -s $ALI root
adb -s $ALI shell mkdir /sdcard/shroud
adb -s $ALI push Audio /sdcard/shroud
