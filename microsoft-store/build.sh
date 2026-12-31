#!/bin/bash
# The package for the Microsoft Store:  store/build.sh "<Identity Name>" "<Publisher CN=…>" "<Publisher display name>" [version a.b.c.0]
set -e; cd "$(dirname "$0")/.."; N="$1"; P="$2"; D="$3"; V="${4:-3.62.0.0}"; S=/tmp/msix_stage; rm -rf $S; cp -rl win $S; rm -rf $S/resources/app; cp -r app $S/resources/app; mkdir -p $S/img; cp store/img/*.png $S/img/
N="$N" P="$P" D="$D" V="$V" python3 - > $S/AppxManifest.xml <<'PY'
import os
from xml.sax.saxutils import escape,quoteattr as q
e=os.environ
print(f'''<?xml version="1.0" encoding="utf-8"?>
<Package xmlns="http://schemas.microsoft.com/appx/manifest/foundation/windows10" xmlns:uap="http://schemas.microsoft.com/appx/manifest/uap/windows10" xmlns:rescap="http://schemas.microsoft.com/appx/manifest/foundation/windows10/restrictedcapabilities" IgnorableNamespaces="uap rescap">
  <Identity Name={q(e["N"])} Publisher={q(e["P"])} Version="{e["V"]}" ProcessorArchitecture="x64"/>
  <Properties><DisplayName>Adventure BD</DisplayName><PublisherDisplayName>{escape(e["D"])}</PublisherDisplayName><Logo>img\\StoreLogo.png</Logo></Properties>
  <Dependencies><TargetDeviceFamily Name="Windows.Desktop" MinVersion="10.0.17763.0" MaxVersionTested="10.0.26100.0"/></Dependencies>
  <Resources><Resource Language="en-us"/><Resource Language="bn-bd"/></Resources>
  <Applications><Application Id="AdventureBD" Executable="Adventure BD.exe" EntryPoint="Windows.FullTrustApplication">
    <uap:VisualElements DisplayName="Adventure BD" Description="Drive across Bangladesh on the real map" BackgroundColor="transparent" Square150x150Logo="img\\Square150x150Logo.png" Square44x44Logo="img\\Square44x44Logo.png">
      <uap:DefaultTile Wide310x150Logo="img\\Wide310x150Logo.png" Square71x71Logo="img\\Square71x71Logo.png" Square310x310Logo="img\\Square310x310Logo.png" ShortName="Adventure BD"/>
    </uap:VisualElements></Application></Applications>
  <Capabilities><Capability Name="internetClient"/><rescap:Capability Name="runFullTrust"/></Capabilities>
</Package>''')
PY
O=/home/claude/play/Adventure_BD_Store.msix; rm -f $O; cd /tmp/mx/b/bin; LD_LIBRARY_PATH=../lib ./makemsix pack -d $S -p $O; ls -la $O
