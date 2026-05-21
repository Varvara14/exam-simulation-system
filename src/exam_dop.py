import random

PHI = 1.618 

def calculate_word_probabilities(word_count):
    probs = []
    remaining = 1.0
    
    for i in range(word_count - 1):
        prob = remaining / PHI
        probs.append(prob)
        remaining -= prob
    
    probs.append(remaining)
    return probs

def choose_word(words, is_male):
    probs = calculate_word_probabilities(len(words))
    
    if not is_male:
        probs = probs[::-1]
    
    return random.choices(words, weights=probs)[0]

def examiner_decides_correct_answers(words):
    correct = set()
    remaining_words = words.copy()
    
    while remaining_words and random.random() < 1/3:
        word = random.choice(remaining_words)
        correct.add(word)
        remaining_words.remove(word)
    
    if not correct and words:
        correct.add(random.choice(words))
    
    return correct


def examiner_mood():
    r = random.random()
    if r < 1/8: 
        return -1
    elif r < 1/8 + 1/4:
        return 1
    else:
        return 0