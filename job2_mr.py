from mrjob.job import MRJob
import json

class Job2ChiSquare(MRJob):
    # Broadcast the globals to all cluster nodes
    FILES = ['globals.json']

    def mapper_init(self):
        with open('globals.json', 'r') as f:
            self.globals = json.load(f)

    def reducer_init(self):
        with open('globals.json', 'r') as f:
            self.globals = json.load(f)

    def mapper(self, _, line):
        try:
            k, v = line.strip().split('\t')
            k = json.loads(k)
            v = int(v)
        except ValueError:
            return

        if k.startswith("T_"):
            term = k[2:]
            yield term, ("T", v)
        elif k.startswith("P|"):
            parts = k.split("|", 2)
            if len(parts) == 3:
                cat = parts[1]
                term = parts[2]
                yield term, ("P", cat, v)

    def reducer(self, term, values):
        t_count = 0
        cat_counts = {}

        for val_type, *data in values:
            if val_type == "T":
                t_count = data[0]
            elif val_type == "P":
                cat, count = data
                cat_counts[cat] = count

        N = self.globals.get("N", 0)

        for cat, pair_count in cat_counts.items():
            c_count = self.globals.get(f"C_{cat}", 0)

            A = pair_count
            B = t_count - A
            C = c_count - A
            D = N - A - B - C

            if A < 0 or B < 0 or C < 0 or D < 0:
                continue
            
            denominator = (A + B) * (C + D) * (A + C) * (B + D)
            if denominator == 0:
                continue

            chi_square = (N * (A * D - B * C)**2) / denominator
            yield cat, [chi_square, term]

if __name__ == '__main__':
    Job2ChiSquare.run()
