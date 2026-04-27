from mrjob.job import MRJob
import re
import json

class job1(MRJob):
    
    def configure_args(self):
        super(job1, self).configure_args()
        self.add_file_arg('--stopwords')

    def mapper_init(self):
        # Load stopwords once per mapper task for efficient filtering.
        with open(self.options.stopwords, 'r', encoding='utf-8') as f:
            self.stop = set(line.strip().lower() for line in f)
        # Assignment-specific token delimiters (whitespace, digits, punctuation).
        self.split_reg = re.compile(r'[\s\d()\[\]{}.!?,;:+=\-_"\'`~#@&*%€$§\\/]+')

    def mapper(self, _, line):
        data = json.loads(line)
        cat = data['category']
        # Use unique terms per review (document frequency, not raw term frequency).
        words = set(w for w in self.split_reg.split(data['reviewText'].lower()) 
                    if len(w) > 1 and w not in self.stop)

        # Global review count N.
        yield "N", 1
        # Reviews per category C(c).
        yield f"C_{cat}", 1
        for w in words:
            # Reviews containing term T(w).
            yield f"T_{w}", 1
            # Reviews in category containing term P(c,w).
            yield f"P_{cat}_{w}", 1

    def combiner(self, key, counts):
        yield key, sum(counts)

    def reducer(self, key, counts):
        yield key, sum(counts)

if __name__ == '__main__':
    job1.run()