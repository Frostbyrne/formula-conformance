#!/usr/bin/env bash
# Fresh install of the latest Apache POI release (6.0.0, Maven Central) and its runtime dependencies into ./lib
# (git-ignored, ~20 MB).  Equivalent Maven coordinate: org.apache.poi:poi-ooxml:6.0.0
# Run a reproducer:  /usr/lib/jvm/java-26-openjdk/bin/java -cp "lib/*" POI1.java
set -euo pipefail
cd "$(dirname "$0")"
M=https://repo1.maven.org/maven2
JARS="
org/apache/poi            poi                    6.0.0
org/apache/poi            poi-ooxml              6.0.0
org/apache/poi            poi-ooxml-lite         6.0.0
org/apache/xmlbeans       xmlbeans               5.4.1
org/apache/logging/log4j  log4j-api              2.26.1
commons-codec             commons-codec          1.23.0
org/apache/commons        commons-collections4   4.6.0
org/apache/commons        commons-math3          3.6.1
commons-io                commons-io             2.22.0
org/apache/commons        commons-compress       1.28.0
org/apache/commons        commons-lang3          3.18.0
com/zaxxer                SparseBitSet           1.3
"
mkdir -p lib
echo "$JARS" | while read -r g a v; do
  [ -z "$g" ] && continue
  f="lib/$a-$v.jar"
  [ -s "$f" ] || curl -fsSL -o "$f" "$M/$g/$a/$v/$a-$v.jar"
  curl -fsSL "$M/$g/$a/$v/$a-$v.jar.sha1" | awk '{print $1"  '"$f"'"}' | sha1sum -c --quiet -
done
echo "ok: $(ls lib | wc -l) jars"
