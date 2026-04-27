from mrjob.job import MRJob
from mrjob.protocol import RawValueProtocol
from mrjob.step import MRStep
import json

class Job3Top75(MRJob):
    INPUT_PROTOCOL = RawValueProtocol
    OUTPUT_PROTOCOL = RawValueProtocol

    def steps(self):
        return [
            MRStep(mapper=self.mapper_parse,
                   reducer=self.reducer_top_75),
            MRStep(mapper=self.mapper_merge,
                   reducer=self.reducer_merged_dict)
        ]

    def mapper_parse(self, _, line):
        try:
            cat, val = line.strip().split('\t', 1)
            cat = json.loads(cat)
            val = json.loads(val)
            yield cat, val
        except ValueError:
            pass

    def reducer_top_75(self, cat, values):
        # Sort descending by chi2, ascending by term name
        sorted_terms = sorted(values, key=lambda x: (-x[0], x[1]))
        top_75 = sorted_terms[:75]

        # Format output string
        formatted_terms = [f"{term}:{chi2:.12g}" for chi2, term in top_75]
        yield None, f"CAT|{cat}|{cat} " + " ".join(formatted_terms)

        # Forward terms to the next step for the merged dictionary
        for chi2, term in top_75:
            yield None, f"MERGED|{term}"

    def mapper_merge(self, _, line):
        if not line:
            return

        if line.startswith("CAT|"):
            _, cat, formatted_line = line.split("|", 2)
            yield cat, formatted_line
        elif line.startswith("MERGED|"):
            _, term = line.split("|", 1)
            yield "*MERGED*", term

    def reducer_merged_dict(self, key, values):
        if key == "*MERGED*":
            unique_terms = sorted(set(values))
            yield None, "merged_dict " + " ".join(unique_terms)
        else:
            yield None, list(values)[0]

if __name__ == '__main__':
    Job3Top75.run()
