set -e
: "${ADV_KEY_PASS:?the password of the signing key is needed}"
cd /home/claude/apk/app; BT=../x/android-16; AJ=../x/android-36/android.jar; python3 www.py
rm -rf o; mkdir -p o/c o/d; $BT/aapt2 compile --dir res -o o/r.zip
$BT/aapt2 link -o o/a.apk -I $AJ --manifest AndroidManifest.xml -A assets o/r.zip --java o/j --auto-add-overlay
javac -nowarn -source 8 -target 8 -bootclasspath $AJ:../x/android-16/core-lambda-stubs.jar -d o/c $(find src o/j -name '*.java') 2>&1 | grep -v "^Note\|warning\|Picked" || true
$BT/d8 --release --min-api 26 --lib $AJ --output o/d $(find o/c -name '*.class')
(cd o/d && zip -q ../a.apk classes.dex); $BT/zipalign -f -p 4 o/a.apk o/b.apk
K=/home/claude/apk/kuakata.jks; [ -f $K ] || keytool -genkeypair -keystore $K -storepass "$ADV_KEY_PASS" -keypass "$ADV_KEY_PASS" -alias k -keyalg RSA -keysize 2048 -validity 10950 -dname "CN=Kuakata Adventure" 2>/dev/null
$BT/apksigner sign --ks $K --ks-pass pass:"$ADV_KEY_PASS" --out ../Adventure_BD.apk o/b.apk; $BT/apksigner verify -v --print-certs ../Adventure_BD.apk 2>&1 | grep -i "verif\|SHA-256" ; ls -la ../Adventure_BD.apk
$BT/aapt2 dump badging ../Adventure_BD.apk | grep -v "^application-label-" | head -20
