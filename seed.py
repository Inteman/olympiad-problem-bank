"""Insert illustrative AI-generated practice problems, not historical contest questions."""
from fastapi.testclient import TestClient
from app import create_app
examples = [
('number theory',1,'Find the remainder when 17 is divided by 5.','১৭ কে ৫ দিয়ে ভাগ করলে ভাগশেষ কত?'),
('number theory',2,'Find all positive divisors of 36.','৩৬ এর সকল ধনাত্মক ভাজক নির্ণয় করো।'),
('number theory',3,'Prove that the square of any odd integer is congruent to 1 modulo 8.','প্রমাণ করো যে যেকোনো বিজোড় পূর্ণসংখ্যার বর্গকে ৮ দিয়ে ভাগ করলে ভাগশেষ ১ হয়।'),
('combinatorics',1,'How many ways can two distinct books be selected from five books?','পাঁচটি ভিন্ন বই থেকে দুটি বই কতভাবে নির্বাচন করা যায়?'),
('combinatorics',2,'How many four-digit numbers have distinct digits?','ভিন্ন অঙ্কবিশিষ্ট চার অঙ্কের সংখ্যা কতটি?'),
('algebra',1,'Solve 3x+7=22.','৩x+৭=২২ সমীকরণটি সমাধান করো।'),
('algebra',2,'If x+1/x=3, find x²+1/x².','x+1/x=৩ হলে x²+1/x² এর মান নির্ণয় করো।'),
('geometry',1,'Find the area of a triangle with base 12 and height 7.','ভূমি ১২ এবং উচ্চতা ৭ বিশিষ্ট ত্রিভুজের ক্ষেত্রফল নির্ণয় করো।'),
]
if __name__=='__main__':
    c=TestClient(create_app())
    existing={p['english'] for p in c.get('/problems',params={'limit':100}).json()}
    for topic,difficulty,english,bengali in examples:
        if english not in existing:
            r=c.post('/problems',json=dict(topic=topic,difficulty=difficulty,english=english,bengali=bengali,source='AI-generated illustrative practice problem'))
            r.raise_for_status()
    print('Sample import complete. Review translations before educational use.')
