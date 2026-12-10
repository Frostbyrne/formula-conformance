#!/usr/bin/env bash
# Fetch pinned Apache POI 6.0.0 jars from Maven Central into lib/ and compile the harness into classes/.
# All outputs (lib/, classes/) are regenerable.  Clean: rm -rf lib classes   (~25 MB)
# JDK: POI 6.0.0 is compiled for Java 17+ (not runnable on the system OpenJDK 1.8), so the harness uses the
# local OpenJDK 26 at $JAVA_HOME (default /usr/lib/jvm/java-26-openjdk); run.sh uses the same JDK.
set -euo pipefail
cd "$(dirname "$0")"
JAVA_HOME="${JAVA_HOME:-/usr/lib/jvm/java-26-openjdk}"
M=https://repo1.maven.org/maven2
# group/path  artifact  version   (exact versions from the poi / poi-ooxml 6.0.0 POMs)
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
mkdir -p lib classes
echo "$JARS" | while read -r g a v; do
  [ -z "$g" ] && continue
  f="lib/$a-$v.jar"
  [ -s "$f" ] || curl -fsSL -o "$f" "$M/$g/$a/$v/$a-$v.jar"
  curl -fsSL "$M/$g/$a/$v/$a-$v.jar.sha1" | awk '{print $1"  '"$f"'"}' | sha1sum -c --quiet -
done
nice -n 19 "$JAVA_HOME/bin/javac" -J-XX:ActiveProcessorCount=1 -encoding UTF-8 -cp "lib/*" -d classes PoiHarness.java
echo '{"op":"info"}' | ./run.sh
