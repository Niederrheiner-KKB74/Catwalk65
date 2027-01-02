"""Verify committed hardware approvals. Only --publish can create tags."""
import argparse
import hashlib
import re
import subprocess


def git(*args):
    return subprocess.check_output(['git', *args])


def require(ok, message):
    if not ok:
        raise SystemExit(message)


def verify_release(stage, target):
    base = f'releases/{stage}/'
    names = {'CATWALK.PRG', 'CATWALK65.D81'}
    # These releases include a short, stage-specific download name.
    if stage in ('stage4e', 'stage4e1', 'stage4e2', 'stage4e3', 'stage4e4', 'stage4e5', 'stage4e6', 'stage4f', 'stage5a', 'stage5b', 'stage5c', 'stage5d', 'stage5e', 'stage5f', 'stage5f1', 'stage5g', 'stage5h', 'stage6a', 'stage6b', 'stage6b1', 'stage6c', 'stage6d', 'stage6d1', 'stage6e', 'stage6f', 'stage6g', 'stage6h', 'stage7', 'stage7a', 'stage8a', 'stage8b', 'stage8c', 'stage8d', 'stage8e', 'stage8f', 'stage8g', 'stage8h'):
        names.add('CW65-' + stage.removeprefix('stage').upper() + '.D81')
    if stage == 'stage7':
        names.add('CATWALK65-1.0-RC1.ZIP')
    if stage == 'stage7a':
        names.add('CATWALK65-1.0-RC2.ZIP')
    if stage == 'stage8h':
        names.update(('CATWALK65-1.1-RC1.ZIP', 'Catwalk65-Spielanleitung.pdf', 'LIESMICH.TXT'))
    lines = git('show', f'{target}:{base}SHA256SUMS').decode('ascii').splitlines()
    digests = {}
    for line in lines:
        match = re.fullmatch(r'([a-f0-9]{64}) [ *]([A-Za-z0-9.-]+)', line)
        require(match and match[2] in names and match[2] not in digests, f'{stage}: malformed SHA256SUMS')
        digests[match[2]] = match[1]
    require(digests.keys() == names, f'{stage}: incomplete SHA256SUMS')
    for name in sorted(names):
        data = git('show', f'{target}:{base}{name}')
        require(data and hashlib.sha256(data).hexdigest() == digests[name],
                f'{stage}: checksum mismatch for {name}')
    subprocess.run(['git', 'diff', '--quiet', target, 'HEAD', '--',
                    *(base + name for name in sorted(names | {'SHA256SUMS'}))], check=True)


def approved_tags():
    entries = git('ls-tree', '-rz', 'HEAD', '--', '.github/stable/').split(b'\0')
    tags = {}
    for entry in filter(None, entries):
        meta, path = entry.decode('ascii').split('\t', 1)
        stage = path.removeprefix('.github/stable/')
        require(meta.startswith('100644 blob ') and re.fullmatch(r'stage[0-9]+[a-z0-9]*', stage),
                'Unexpected approval file in .github/stable/')
        target = git('show', 'HEAD:' + path).decode('ascii').strip()
        require(re.fullmatch(r'[0-9a-f]{40}', target), f'{stage}: expected full commit ID')
        require(git('cat-file', '-t', target).strip() == b'commit', f'{stage}: not a commit')
        subprocess.run(['git', 'merge-base', '--is-ancestor', target, 'HEAD'], check=True)
        verify_release(stage, target)
        tags[f'refs/tags/{stage}-stable'] = target
    require(tags, 'No approved stages found')
    return tags


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--publish', action='store_true', help='push missing stable tags to origin')
    args = parser.parse_args()
    approved = approved_tags()
    remote = {}
    for line in git('ls-remote', '--tags', 'origin').decode('utf-8').splitlines():
        sha, ref = line.split('\t', 1)
        remote[ref] = sha
    missing = []
    for ref, target in approved.items():
        current = remote.get(ref + '^{}', remote.get(ref))
        require(current in (None, target), f'{ref} already points to {current}, expected {target}')
        if current is None:
            missing.append(f'{target}:{ref}')
        print(f'{ref} {target} {"verified" if current else "missing"}')
    if missing and args.publish:
        # Never force a ref update. A conflicting concurrent push must fail.
        subprocess.run(['git', 'push', '--atomic', 'origin', *missing], check=True)


if __name__ == '__main__':
    main()
