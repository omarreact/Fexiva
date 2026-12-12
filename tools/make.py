"""Full build: HTML site -> WordPress theme -> downloads. Run this after any change."""
import subprocess, sys, os
d = os.path.dirname(os.path.abspath(__file__))
for s in ('build.py', 'wp_theme.py', 'package.py'):
    subprocess.run([sys.executable, os.path.join(d, s)], check=True, cwd=d)
