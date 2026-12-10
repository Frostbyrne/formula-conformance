#!/usr/bin/env bash
# Start the POI harness (stdin/stdout JSON lines).  Single core, small heap, serial GC.
cd "$(dirname "$0")"
JAVA_HOME="${JAVA_HOME:-/usr/lib/jvm/java-26-openjdk}"
exec taskset -c "${POI_CPU:-3}" "$JAVA_HOME/bin/java" -XX:ActiveProcessorCount=1 -XX:+UseSerialGC -Xmx768m \
  -Djava.awt.headless=true -Dlog4j2.statusLoggerLevel=OFF \
  -cp "classes:lib/*" PoiHarness "$@"
