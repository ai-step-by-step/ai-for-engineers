// Recorded runs
window.DATA = {
 "groups": [
  "It fails or it is slow, since a release",
  "It stopped, and nothing is left",
  "It stopped, and orders are waiting",
  "It comes and goes, or no release explains it"
 ],
 "who": "Real results, one round of the twenty alerts. The other two rounds of the small and the medium model gave the same totals. Parameters are the numbers that a model learned: they say how big it is.",
 "models": [
  {
   "name": "Small",
   "what": "Qwen2.5 of 1.5 billion parameters. It runs on our computer.",
   "right": 0,
   "by": [
    [
     0,
     6
    ],
    [
     0,
     6
    ],
    [
     0,
     3
    ],
    [
     0,
     5
    ]
   ],
   "tokens": "It looked at the system. Then it wrote the names of the endings, and never called one."
  },
  {
   "name": "Medium",
   "what": "Qwen3 of 4 billion parameters. It runs on our computer.",
   "right": 16,
   "by": [
    [
     6,
     6
    ],
    [
     2,
     6
    ],
    [
     3,
     3
    ],
    [
     5,
     5
    ]
   ],
   "tokens": "It read 1,271 tokens for each alert, in 2.1 calls."
  },
  {
   "name": "Large",
   "what": "Claude Opus 5.6, one of today. It runs in the computers of a company.",
   "right": 20,
   "by": [
    [
     6,
     6
    ],
    [
     6,
     6
    ],
    [
     3,
     3
    ],
    [
     5,
     5
    ]
   ],
   "tokens": "It saw the twenty together, one time, with the answer of the tool already written. So its tokens cannot be compared."
  }
 ],
 "teams": [
  {
   "who": "The data cannot leave our computer",
   "need": "An alert with orders waiting must not be closed. If the agent wakes somebody for nothing a few times, they accept it.",
   "says": [
    [
     0,
     "It stays in the computer, but it did not end any alert. With this program, it cannot do the job."
    ],
    [
     1,
     "It called a person in the three alerts with orders waiting. Its four mistakes wake somebody for nothing, and this team accepts that."
    ],
    [
     0,
     "It has the best result. But the data would go to another company, and this team cannot do that."
    ],
    [
     1,
     "Also right. For these twenty, four rules of code are enough: we wrote them, and they end the twenty well. An agent is worth it when alerts arrive that no rule explains."
    ]
   ]
  },
  {
   "who": "Two people, tired of waking up",
   "need": "They already use an outside service. They want no false calls, no orders forgotten, and no failure closed by mistake.",
   "says": [
    [
     0,
     "It did not end any alert. Somebody would have to attend them all."
    ],
    [
     0,
     "With these instructions, it woke somebody for nothing in four alerts of twenty. It is a good idea to repair the instructions first: in lesson 24, three more sentences removed those four. But then it closed two slow systems by mistake, so it was still not enough for this team."
    ],
    [
     1,
     "It ended the twenty well, without a false call. But it did not work as it would work here: they should try it with one alert at a time, and add the difficult ones of each month."
    ],
    [
     1,
     "Also right. For these twenty, four rules of code are enough: we wrote them, and they end the twenty well. An agent is worth it when alerts arrive that no rule explains."
    ]
   ]
  },
  {
   "who": "They only ask one thing",
   "need": "“Was there a release in the ten minutes before the alert?” Nothing more.",
   "says": [
    [
     0,
     "It did not give any answer that our program could use."
    ],
    [
     0,
     "It can do it. But there is an answer with no doubt, and with no tokens."
    ],
    [
     0,
     "It can do it. But there is an answer with no doubt, and with no tokens."
    ],
    [
     1,
     "The hour of the release is a number. Code compares two hours, and it gives the same answer each time."
    ]
   ]
  }
 ],
 "third": "This is the shortest way, with two calls. In our runs with one hundred lines more, 16 of 20 alerts needed a third call, and the average was 6,149 tokens.",
 "tokens": {
  "start": 600,
  "short": 94,
  "long": 2477
 },
 "long": "And more text can also make the answer worse. In our test, we kept the same instructions, the third ones of lesson 24, and changed only what the tool returned. With one hundred normal lines more, this model ended 11 of 20 alerts well, and not 16. It sent 18 of the 20 to a person, and not 12. Only 14 needed one.",
 "done": [
  [
   "Only what it needs",
   16,
   "1,899"
  ],
  [
   "And one hundred lines more",
   11,
   "11,275"
  ]
 ],
 "load": {
  "person": 6,
  "team": 60,
  "use": {
   "short": [
    1472,
    2.25
   ],
   "long": [
    6149,
    2.8
   ]
  },
  "calls": 60,
  "tokens": 100000,
  "share": {
   "short": 0.6,
   "long": 0.9
  }
 },
 "limits": "The limits are invented: 60 calls and 100,000 tokens in a minute, and 6 alerts in an hour for one person, or 60 for a team. The page of your service has yours. The rest is measured or supposed: each alert uses the tokens and the calls of our runs, on average, and a part of them ends in front of a person: 12 of 20 with the short answers, and 18 of 20 with the long ones, in cases that we chose. Your part can be much smaller. We suppose that five alerts come from the same failure.",
 "reserve": [
  [
   "It fails or it is slow, since a release",
   6,
   0,
   6
  ],
  [
   "It stopped, and nothing is left",
   2,
   0,
   6
  ],
  [
   "It stopped, and orders are waiting",
   3,
   0,
   3
  ],
  [
   "It comes and goes, or no release explains it",
   5,
   0,
   5
  ]
 ],
 "let": [
  [
   "The same as the first model",
   0,
   "In our runs it did not end any alert. The system would look attended, and nobody would know that it is not."
  ],
  [
   "Nothing: the alerts wait",
   0,
   "The orders also wait, and nobody knows it. And you do not know when the service comes back."
  ],
  [
   "Nothing alone: code calls a person, with what the tool saw",
   1,
   "This reserve did not pass, so it does not decide. The data still arrives to somebody who can. If a reserve passes your cases, it can do more. The four rules of code pass these twenty, so they can be a reserve too."
  ]
 ],
 "train": [
  [
   "A model of 1.5 billion, only with the names of the teams",
   "19 of 40",
   "Nothing else."
  ],
  [
   "The same one, with the rules in the instructions",
   "22 of 40",
   "The rules, written."
  ],
  [
   "The same one, with the rules and 10 examples",
   "33 of 40",
   "Ten messages, with their right team."
  ],
  [
   "Another type of model, that only compares texts (embeddings)",
   "35 of 40",
   "100 examples. It cannot write, and here nobody needs it to."
  ],
  [
   "A smaller one, of 0.5 billion, trained with 100 examples",
   "33 to 36 of 40",
   "100 examples, and a training for each change. We trained it three times: 36, 33, and 35."
  ]
 ],
 "py": "runs = {   # for each version: jobs, tokens read, tokens written, jobs that ended well\n    \"only what it needs\": (20, 29450, 928, 16),\n    \"one hundred lines more\": (20, 122985, 1035, 11),\n}\nfor name, (jobs, read, wrote, good) in runs.items():\n    print(name)\n    print(\"  tokens for each job:            \", round((read + wrote) / jobs))\n    print(\"  tokens for each job done well:  \", round((read + wrote) / good) if good else \"no job ended well\")",
 "small": "Qwen3 of 4 billion parameters is qwen3:4b-instruct, in Ollama, temperature 0.7, three times each alert, each one alone. When it wrote a call as normal text, such as close{\"why\": …}, our program accepted it. Claude Opus 5.6 worked inside Claude Code, one time: it received the alerts together in one message, with the answer of the tool already written, so it could compare them. The shop and its alerts are invented, and we wrote the right endings before the first run. The small model is Qwen2.5-1.5B-Instruct, transformers 5.27, temperature 0.7, three times: 0 of 60. The test with one hundred lines more was done one time, with the third version of the instructions of lesson 24. The 40 messages are from another test of ours: Qwen2.5 of 0.5 and 1.5 billion parameters, and bge-small-en-v1.5."
};
