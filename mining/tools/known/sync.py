"""Keeps the private sync repo up to date with Anki. launchd starts it on the learner's Mac. No Claude.

    python3 sync.py --install <clone of the private repo>   copy the scripts and rules there and start the launchd job. Run again after changing one
    python3 sync.py --remove                                stop it
    python3 <clone>/bin/sync.py [--now]                     one run. --now doesn't wait for Anki to close

A run starts when the collection changes, at login and at 12:30. It waits until Anki is closed, or left alone for half an hour.
Then: newest version from GitHub, read a copy of Anki, rebuild the list, commit, push. status.json says how the last run went.
The clone always starts from what is on GitHub: everything this script writes is made again from Anki, so there is nothing to merge.
Claude writes only card-terms.json, unknown.json and settings.json (and the list made from them): read_anki_cards.md.
"""
import datetime, json, os, plistlib, shutil, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import anki_export
NAME = 'com.audioprime.known-sync'; PLIST = os.path.expanduser(f'~/Library/LaunchAgents/{NAME}.plist'); LOG = os.path.expanduser(f'~/Library/Logs/{NAME}.log')
SCRIPTS = ('anki_export.py', 'known_list.py', 'sync.py'); RULES = ('RULES.md', 'read_anki_cards.md', '../../prompts/ingest.md'); QUIET = 30 * 60; MOST_LOST = 0.2

def run(*cmd, cwd=None):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, env={**os.environ, 'GIT_SSH_COMMAND': 'ssh -o BatchMode=yes -o ConnectTimeout=20'})
    if r.returncode: raise RuntimeError(f"{os.path.basename(cmd[0])} {cmd[1] if len(cmd) > 1 else ''}: {(r.stderr or r.stdout).strip()[-400:]}")
    return r.stdout.strip()

def ready(collection, now, anki_open):
    changed = max(os.path.getmtime(collection + e) for e in ('', '-wal') if os.path.exists(collection + e))
    return not anki_open or now - changed > QUIET

def known(folder):
    p = os.path.join(folder, 'cards.json')
    return {i for i, c in json.load(open(p)).items() if c['state'] == 'known'} if os.path.exists(p) else set()

def choice(folder):
    p = os.path.join(folder, 'settings.json')
    return json.load(open(p))['decks'] if os.path.exists(p) else None

def update(folder, collection):
    '''Reads Anki into the folder. Refuses when far too many cards stopped counting at once: that is a broken copy, not forgetting.'''
    before, was = known(folder), json.load(open(p))['decks_used'] if os.path.exists(p := os.path.join(folder, 'status.json')) else None
    py = lambda script, *a: run(sys.executable, os.path.join(HERE, script), folder, *a)
    py('anki_export.py', '--accept', '--collection', collection)
    lost = len(before - known(folder))
    if was == choice(folder) and lost > MOST_LOST * len(before): raise RuntimeError(f'{lost} of {len(before)} cards stopped counting at once. Nothing was kept.')
    return json.loads(py('known_list.py'))

def git_run(folder, collection):
    git = lambda *a: run('git', *a, cwd=folder)
    for attempt in (1, 2):
        git('fetch', '-q', 'origin', 'main'); git('reset', '-q', '--hard', 'origin/main')
        try: counts, error = update(folder, collection), None
        except Exception as e: git('reset', '-q', '--hard', 'origin/main'); counts, error = None, str(e)
        if not error and not git('status', '--porcelain'): return 'nothing new'
        old = json.load(open(p)) if os.path.exists(p := os.path.join(folder, 'status.json')) else {}
        if error and old.get('error') == error: return error                          # already reported
        anki_export.save(p, {'at': datetime.datetime.now().astimezone().isoformat(timespec='seconds'), 'error': error, 'decks_used': choice(folder), 'counts': counts or old.get('counts')})
        git('add', '-A'); git('commit', '-qm', 'Sync failed' if error else 'Anki sync')
        try: git('push', '-q', 'origin', 'HEAD:main'); return error or 'sent: ' + json.dumps(counts)
        except RuntimeError:
            if attempt == 2: raise                                                    # someone pushed in between: start over once

def install(folder):
    folder = os.path.abspath(folder); os.makedirs(folder + '/bin', exist_ok=True)
    for s in SCRIPTS: shutil.copyfile(os.path.join(HERE, s), f'{folder}/bin/{s}')
    for s in RULES: shutil.copyfile(os.path.join(HERE, s), f'{folder}/bin/{os.path.basename(s)}')
    anki = anki_export.ANKI
    job = {'Label': NAME, 'ProgramArguments': [shutil.which('python3'), f'{folder}/bin/sync.py'], 'WatchPaths': [anki, anki + '-wal'], 'RunAtLoad': True,
           'StartCalendarInterval': {'Hour': 12, 'Minute': 30}, 'ThrottleInterval': 60, 'ProcessType': 'Background', 'StandardOutPath': LOG, 'StandardErrorPath': LOG,
           'EnvironmentVariables': {'PATH': '/usr/bin:/bin:/usr/sbin:/sbin', 'PYTHONDONTWRITEBYTECODE': '1'}}
    subprocess.run(['launchctl', 'bootout', f'gui/{os.getuid()}/{NAME}'], capture_output=True)
    with open(PLIST, 'wb') as f: plistlib.dump(job, f)
    time.sleep(1); run('launchctl', 'bootstrap', f'gui/{os.getuid()}', PLIST)

def main():
    a = sys.argv[1:]
    if a[:1] == ['--install']: install(a[1]); print('installed'); return
    if a == ['--remove']: subprocess.run(['launchctl', 'bootout', f'gui/{os.getuid()}/{NAME}']); os.path.exists(PLIST) and os.remove(PLIST); return
    while '--now' not in a and not ready(anki_export.ANKI, time.time(), subprocess.run(['pgrep', '-x', 'Anki'], capture_output=True).returncode == 0): time.sleep(20)
    time.sleep(0 if '--now' in a else 3)
    try: said = git_run(os.path.dirname(HERE), anki_export.ANKI)
    except Exception as e: said = f'not sent, will try again: {e}'
    print(datetime.datetime.now().isoformat(timespec='seconds'), said, flush=True)

if __name__ == '__main__': main()
