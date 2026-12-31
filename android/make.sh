cd /home/claude/apk/app; BT=../sdk/android-15; J=../sdk/android-35/android.jar; unset JAVA_TOOL_OPTIONS
mkdir -p out/cls out/dex; $BT/aapt2 compile --dir res -o out/res.zip && $BT/aapt2 link -o out/u.apk -I $J --manifest AndroidManifest.xml -A assets --java out/gen out/res.zip || exit 1
javac -nowarn -source 11 -target 11 -classpath $J -d out/cls $(find src out/gen -name '*.java') 2>&1 | grep -v -i warning
$BT/d8 --min-api 26 --lib $J --output out/dex $(find out/cls -name '*.class') || exit 1; (cd out/dex && zip -q ../u.apk classes.dex)
$BT/zipalign -f -p 4 out/u.apk out/a.apk
[ -f ../hcbd.jks ] || keytool -genkeypair -keystore ../hcbd.jks -storepass "$HCBD_PASS" -keypass "$HCBD_PASS" -alias hcbd -keyalg RSA -keysize 2048 -validity 10000 -dname "CN=Baluka Soft, C=BD"
$BT/apksigner sign --ks ../hcbd.jks --ks-pass pass:$HCBD_PASS --out ../HighwayCrashBD.apk out/a.apk; $BT/apksigner verify -v ../HighwayCrashBD.apk | head -5; $BT/aapt2 dump badging ../HighwayCrashBD.apk | grep -E "package|label|launchable|sdk|target"; ls -la ../HighwayCrashBD.apk; unzip -l ../HighwayCrashBD.apk | tail -25
