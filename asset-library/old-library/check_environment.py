import os,sys,subprocess
if sys.version_info < (3,10):raise SystemExit('Use Python 3.10 or newer')
import numpy
from wardrobe import check_base
check_base()
print(sys.version, 'NumPy',numpy.__version__, 'VV1.4 fingerprint OK')
java=os.getenv('WARDROBE_JAVA','java')
subprocess.run([java,'-version'],check=True)
subprocess.run([java,'-m','jdk.compiler/com.sun.tools.javac.Main','-version'],check=True)
print('Use a full JDK 17 or 21. The export was verified on JDK 21.')
