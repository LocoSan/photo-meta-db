import glob

for pattern in ('photos/**/*.py', 'photos/**/*.html'):
    for path in glob.glob(pattern, recursive=True):
        raw = open(path, 'rb').read()
        try:
            raw.decode('utf-8')
        except UnicodeDecodeError:
            with open(path, 'w', encoding='utf-8', newline='') as f:
                f.write(raw.decode('cp1251'))
            print('fixed', path)
print('done')