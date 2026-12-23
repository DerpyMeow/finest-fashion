import zipfile,glob,subprocess,pathlib,re,sys
z=zipfile.ZipFile(glob.glob('../../*1.14*jar')[0])
for n in z.namelist():
 if n.endswith('.class') and n.startswith("dev/"):
  z.extract(n)
  if ('/look/' in n or 'Player' in n or 'elestial' in n or 'Avatar' in n) and not '$' in n:print(n.split('/')[-1][:-6],end=' ')
print()
