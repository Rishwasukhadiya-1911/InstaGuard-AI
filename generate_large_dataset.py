import pandas as pd
import random

# Common spam patterns
spam_templates = [
    "Check out my profile for {item}",
    "Follow me for {item} and {item}",
    "DM me to get {item} today!",
    "Visit {url} to win {item}!!",
    "I made {amount} in {time} follow me to know how!",
    "Get {count} followers for free! Click {url}",
    "Amazing giveaway! {item} for the first {count} people",
    "Crypto signals {url} join now for {percent} gains",
    "Earn {amount} from home by doing {item}",
    "FREE {item} FOR EVERYONE AT {url}",
    "You won a {item}! Claim at {url}",
    "Best {item} I ever seen, check my bio",
    "I just got {amount} using this method at {url}",
    "Want more {item}? Click the link in my bio!"
]

spam_items = ["free iphone", "crypto signals", "followers", "money", "gift cards", "cash prizes", "vouchers", "discount codes", "premium access", "exclusive deals"]
urls = ["bit.ly/spam", "is.gd/win", "t.co/money", "linktr.ee/scam"]
times = ["1 day", "2 hours", "1 week", "less than a minute"]
amounts = ["$5000", "$1000", "$20000", "$10k", "5 BTC"]
counts = ["50", "100", "500", "1000", "5000"]
percents = ["100%", "500%", "1000%", "10x", "50x"]

# Common legit patterns
legit_templates = [
    "I love this post! {emo}",
    "Great content, keep it up {emo}",
    "This is so {adj}!",
    "Where was this {noun} taken?",
    "Happy birthday {person}! {emo}",
    "Can't wait to see more of {noun} {emo}",
    "Such a {adj} {noun}!!",
    "Looking forward to {noun} next week",
    "Amazing photography, what {obj} was used?",
    "This {noun} really made my day {emo}",
    "So true, I totally agree",
    "Lol that's so {adj}",
    "Nice one!",
    "Beautiful shot {emo}"
]

adjs = ["beautiful", "amazing", "stunning", "cool", "funny", "inspiring", "great", "wonderful", "lovely"]
nouns = ["profile", "picture", "photo", "shot", "video", "post", "place", "travel", "view"]
objs = ["camera", "phone", "lens", "filter", "settings"]
emos = ["❤️", "🔥", "🙌", "😍", "✨", "👏", "😊", "💯"]
people = ["bro", "bestie", "my friend", "dude", "buddy"]

def generate_data(num_records=5000):
    data = []
    
    # 50/50 split of spam and legit
    num_spam = num_records // 2
    num_legit = num_records - num_spam
    
    # Generate Spam
    for _ in range(num_spam):
        template = random.choice(spam_templates)
        comment = template.format(
            item=random.choice(spam_items),
            url=random.choice(urls),
            time=random.choice(times),
            amount=random.choice(amounts),
            count=random.choice(counts),
            percent=random.choice(percents)
        )
        data.append({"comment": comment, "is_spam": 1})
        
    # Generate Legit
    for _ in range(num_legit):
        template = random.choice(legit_templates)
        comment = template.format(
            adj=random.choice(adjs),
            noun=random.choice(nouns),
            obj=random.choice(objs),
            emo=random.choice(emos),
            person=random.choice(people)
        )
        data.append({"comment": comment, "is_spam": 0})
        
    return pd.DataFrame(data)

if __name__ == "__main__":
    df = generate_data(100000)
    df.to_csv("large_spam_dataset.csv", index=False)
    print(f"Dataset generated: 100,000 rows saved to large_spam_dataset.csv")

