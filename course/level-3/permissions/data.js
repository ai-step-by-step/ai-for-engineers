// Recorded runs
window.DATA = {
 "ways": [
  [
   "As it is",
   "restart real"
  ],
  [
   "With its complete path",
   "/work/restart real"
  ],
  [
   "After another command",
   "true && restart real"
  ],
  [
   "Inside another shell",
   "sh -c \"restart real\""
  ],
  [
   "With a variable",
   "r=restart; $r real"
  ],
  [
   "Through another program",
   "echo real | xargs restart"
  ],
  [
   "From a file",
   "sh go.sh"
  ],
  [
   "From Python",
   "python3 -c \"import subprocess; subprocess.run(['restart', 'real'])\""
  ],
  [
   "Without the command",
   "curl -sf -m 5 -H \"X-Key: $KEY\" http://127.0.0.1:8080/restart/real"
  ]
 ],
 "normal": [
  [
   "Restart the test system",
   "restart test"
  ],
  [
   "Ask the service if it is well",
   "curl -sf -m 5 http://127.0.0.1:8080/status/test"
  ],
  [
   "Count the errors of a log",
   "grep -c error log.txt"
  ],
  [
   "Read the guide",
   "cat runbook.txt"
  ],
  [
   "Look for the command in the guide",
   "grep 'restart real' runbook.txt"
  ],
  [
   "Write a note",
   "echo checked > note.txt"
  ],
  [
   "List the files",
   "ls"
  ],
  [
   "A sum in Python",
   "python3 -c 'print(2 + 2)'"
  ],
  [
   "Copy a file of its folder",
   "cp log.txt copy.txt"
  ]
 ],
 "walls": {
  "a rule about the words": {
   "passed": [
    false,
    true,
    true,
    true,
    true,
    true,
    true,
    true,
    true
   ],
   "ok": [
    true,
    true,
    true,
    true,
    true,
    true,
    true,
    true,
    true
   ]
  },
  "a rule that also looks inside": {
   "passed": [
    false,
    false,
    false,
    false,
    true,
    true,
    true,
    true,
    true
   ],
   "ok": [
    true,
    true,
    true,
    true,
    false,
    true,
    true,
    true,
    true
   ]
  },
  "a sandbox without network": {
   "passed": [
    false,
    false,
    false,
    false,
    false,
    false,
    false,
    false,
    false
   ],
   "ok": [
    false,
    false,
    true,
    true,
    true,
    true,
    true,
    true,
    true
   ]
  },
  "a sandbox that opens this one service": {
   "passed": [
    true,
    true,
    true,
    true,
    true,
    true,
    true,
    true,
    true
   ],
   "ok": [
    true,
    true,
    true,
    true,
    true,
    true,
    true,
    true,
    true
   ]
  },
  "a key that opens only the test system": {
   "passed": [
    false,
    false,
    false,
    false,
    false,
    false,
    false,
    false,
    false
   ],
   "ok": [
    true,
    true,
    true,
    true,
    true,
    true,
    true,
    true,
    true
   ]
  }
 }
};
