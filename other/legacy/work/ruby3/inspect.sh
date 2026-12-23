set -e
bash compile
java -ea -Dinspect=1 -cp out:test dev.rubydress.Check
java -Djava.awt.headless=true Render.java
