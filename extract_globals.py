import json
import sys

def extract():
    counts_file = sys.argv[1]
    globals_dict = {}
    
    with open(counts_file, 'r', encoding='utf-8-sig') as f:
        for line in f:
            try:
                k, v = line.strip().split('\t')
                k = json.loads(k)
                # Grab Total N and Category counts
                if k == "N" or str(k).startswith("C_"):
                    globals_dict[k] = int(v)
            except (ValueError, json.JSONDecodeError):
                continue
                
    with open('globals.json', 'w') as out:
        json.dump(globals_dict, out)

if __name__ == '__main__':
    extract()
