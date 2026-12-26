// Recorded runs
window.DATA = {
 "sets": {
  "old/old/med": {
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
   ]
  },
  "new/new/med": {
   "right": 18,
   "by": [
    [
     4,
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
   ]
  },
  "old/new/med": {
   "right": 14,
   "by": [
    [
     6,
     6
    ],
    [
     0,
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
   ]
  },
  "new/old/med": {
   "right": 16,
   "by": [
    [
     3,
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
     4,
     5
    ]
   ]
  },
  "old/old/big": {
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
   ]
  },
  "new/new/big": {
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
   ]
  },
  "old/new/big": {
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
   ]
  },
  "new/old/big": {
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
   ]
  }
 },
 "groups": [
  "It fails or it is slow, since a release",
  "It stopped, and nothing is left",
  "It stopped, and orders are waiting",
  "It comes and goes, or no release explains it"
 ],
 "models": [
  [
   "med",
   "Medium",
   "Qwen3 of 4 billion parameters"
  ],
  [
   "big",
   "Large",
   "Claude Opus 5.6"
  ]
 ],
 "mon": "16 of 20",
 "thu": "18 of 20",
 "fri": "14 of 20",
 "case": "On Thursday, two things changed. That night, the payments failed after a release. The agent used to propose to undo it, and this time it woke a person.",
 "who": "Alerts that ended well. Real runs of Qwen3 of 4 billion parameters, the first of three rounds with each set. The other rounds gave the same totals, except the instructions of Thursday with the tool of Monday, that got 16, 16, and 15. The story is invented.",
 "now": "And with a large model? Claude Opus 5.6 ended the twenty well with the four sets, and it told us that the units were different. It saw the twenty together, so it could compare them. It is not a reason to mix pieces: 400 looks strange next to “around 0.5”, but a mixture can also look normal, and then the model has nothing to notice.",
 "small": "Qwen3 of 4 billion parameters is qwen3:4b-instruct, in Ollama, temperature 0.7, three times each alert, each one alone. When it wrote a call as normal text, such as close{\"why\": …}, our program accepted it. Claude Opus 5.6 worked inside Claude Code, one time: it received the alerts together in one message, with the answer of the tool already written, so it could compare them. The shop and its alerts are invented, and we wrote the right endings before the first run. We changed the unit on purpose."
};
