"""Original annotated response material and replaceable retrieval index."""
from dataclasses import dataclass
from .nlu import ExemplarIndex, terms
@dataclass(frozen=True)
class Card:
    id:str
    act:str
    examples:tuple[str,...]
    variants:tuple[str,...]
    topic:str=""
    minimum_trust:int=-3
    maximum_trust:int=3

# Text variants preserve the same basic social act, not alternative facts.
CARDS=(
 Card("greet","greet",("hello","good evening"),("Good evening. Do come in.","Come in, by all means.","Well, hello there.")),
 Card("return_visit","greet",("hello again","good evening"),("Good to see you again.","We meet again. Come in.","Well, back again."),minimum_trust=0),
 Card("seat","courtesy",("may i sit down","can i take a seat"),("Certainly. Sit down.","By all means, take a seat.","Do sit.")),
 Card("farewell","farewell",("goodbye","i must go"),("Good night. Mind the step.","Very well. Until next time.","I won't keep you.")),
 Card("thanks","thanks",("thank you","much appreciated"),("Not at all.","Think nothing of it.","Quite all right.")),
 Card("compliment","compliment",("you are very clever","i admire your work"),("Flattery is a poor substitute for evidence.","Well, I shall take that as a compliment.","How very generous of you.")),
 Card("insult","insult",("you are a fool","you are stupid"),("Insults are not arguments.","If that is all you have to say, we needn't continue.","You might try making a point instead.")),
 Card("disagree","disagree",("i disagree","i am not convinced","that is mistaken"),("We need not agree. What is your objection?","I should like to hear your reasons.","Where exactly do we differ?")),
 Card("concern","concern",("i am worried","a friend is sick","i feel sad"),("That sounds rather troubling. How are things now?","I am sorry to hear it. Has anything changed?","You needn't explain if you would rather not.")),
 Card("family_concern","concern",("my daughter is sick","my brother is ill","my son is unwell"),("I am sorry to hear that. How are they doing now?","Is there any improvement?","That must be worrying. How are things today?")),
 Card("disclosure","disclosure",("i made something","i started a project","i went somewhere"),("Tell me a little about that.","And how did you find it?","What put you on to that in the first place?")),
 Card("elaborate","elaborate",("tell me more","why is that","what else"),("There is more than one way of looking at it.","One ought to consider the other possibilities.","I would distinguish the idea from the evidence.")),
 Card("return","return",("back to the subject","let us return"),("Yes, let us get back to it.","Quite. We had not finished with that.","Very well, back to the matter at hand.")),
 Card("joke","joke",("that was a joke","only joking"),("A joke is sometimes more revealing than an argument.","Well, I see your point.","Very droll.")),
 Card("science","opinion",("what do you think about science","opinion of experiments","scientific method"),("An experiment should make it possible to discover that one is wrong.","I prefer evidence to a comfortable explanation.","The result is worth little if it cannot be checked."),"science"),
 Card("imagination","opinion",("what is your opinion of imagination","what do you think of imagination","do you value imagination"),("Imagination is indispensable, provided one does not mistake it for evidence.","Without imagination, we should have very little worth testing.","An imaginative proposal is a beginning, not a conclusion."),"imagination"),
 Card("music","opinion",("what do you think of music","do you like music"),("Music interests me more when it surprises me.","I prefer a little invention to endless repetition.","A fine composition need not be a comfortable one."),"music"),
 Card("chance","opinion",("opinion of chance","what do you think about randomness","nature of chance"),("An accident is not an explanation. It may be an excellent beginning for one.","Chance is rather useful when it forces us to reconsider an assumption.","The interesting question is what we can learn from an unexpected result."),"chance"),
 Card("books","opinion",("do you like books","what do you think of reading","do you enjoy literature"),("A book ought to leave one with something to argue about.","I have little use for a book that merely confirms one's prejudices.","A good author makes a disagreeable idea worth considering."),"book"),
 Card("correction","correction",("no i meant something else","actually i meant the other one"),("I see. I had the wrong idea.","Ah, I misunderstood you.","That is a different matter.")),
 Card("interrupt","interrupt",("one moment","hold on","wait a moment"),("Of course.","Very well.","Go on.")),
 Card("repair","unknown",("i don't understand","not sure what you mean"),("I'm not quite sure I follow. What do you mean?","Would you put that another way?","I may have misunderstood you.")),
)
BY_ID={c.id:c for c in CARDS}
INDEX=ExemplarIndex((ex,c.id) for c in CARDS for ex in c.examples)

def retrieve(text,act,topic,trust,limit=4):
    scores={}
    for score,key,_ in INDEX.score(text):
        card=BY_ID[key]
        if card.act!=act or not card.minimum_trust<=trust<=card.maximum_trust:
            continue
        if card.topic and card.topic not in terms(topic):
            continue
        # Topic-specific opinions require actual topic evidence.
        scores[key]=max(scores.get(key,0),score)
    return [(BY_ID[k],v) for k,v in sorted(scores.items(),key=lambda p:(p[1],p[0]),reverse=True)[:limit] if v>=.12 or act not in {"opinion","question","unknown"}]
