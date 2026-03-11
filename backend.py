#!/usr/bin/env python3
"""
DriftLens Backend — Pure Python stdlib (no external dependencies)
Run: python3 backend.py
API: http://localhost:8000
"""

import json
import sqlite3
import hashlib
import hmac
import os
import math
import random
import threading
from datetime import datetime, timezone
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

DB_PATH = "driftlens.db"

# ─── SEED DATA ────────────────────────────────────────────────────────────────

INSTRUCTORS = [
    {"user_id": "INS0000001", "name": "Dr. Priya Sharma",   "email": "priya.sharma@edu.in",    "password": "Priya@2025"},
    {"user_id": "INS0000002", "name": "Prof. Arjun Mehta",  "email": "arjun.mehta@edu.in",     "password": "Arjun@2025"},
]

STUDENTS = [
    {"user_id": "STU0000001", "name": "Aanya Kapoor",    "email": "aanya@student.edu",   "password": "Aanya@2025",  "instructor_id": "INS0000001"},
    {"user_id": "STU0000002", "name": "Rohan Verma",     "email": "rohan@student.edu",   "password": "Rohan@2025",  "instructor_id": "INS0000001"},
    {"user_id": "STU0000003", "name": "Sneha Pillai",    "email": "sneha@student.edu",   "password": "Sneha@2025",  "instructor_id": "INS0000001"},
    {"user_id": "STU0000004", "name": "Dev Bhatia",      "email": "dev@student.edu",     "password": "Dev@2025",    "instructor_id": "INS0000001"},
    {"user_id": "STU0000005", "name": "Kavya Nair",      "email": "kavya@student.edu",   "password": "Kavya@2025",  "instructor_id": "INS0000001"},
    {"user_id": "STU0000006", "name": "Aryan Singh",     "email": "aryan@student.edu",   "password": "Aryan@2025",  "instructor_id": "INS0000001"},
    {"user_id": "STU0000007", "name": "Meera Iyer",      "email": "meera@student.edu",   "password": "Meera@2025",  "instructor_id": "INS0000001"},
    {"user_id": "STU0000008", "name": "Ishaan Dubey",    "email": "ishaan@student.edu",  "password": "Ishaan@2025", "instructor_id": "INS0000001"},
    {"user_id": "STU0000009", "name": "Tanvi Rao",       "email": "tanvi@student.edu",   "password": "Tanvi@2025",  "instructor_id": "INS0000001"},
    {"user_id": "STU0000010", "name": "Karan Malhotra",  "email": "karan@student.edu",   "password": "Karan@2025",  "instructor_id": "INS0000001"},
    {"user_id": "STU0000011", "name": "Pooja Gupta",     "email": "pooja@student.edu",   "password": "Pooja@2025",  "instructor_id": "INS0000002"},
    {"user_id": "STU0000012", "name": "Nikhil Saxena",   "email": "nikhil@student.edu",  "password": "Nikhil@2025", "instructor_id": "INS0000002"},
]

QUIZZES = [
    {
        "quiz_id": "QZ001", "title": "Data Structures Fundamentals",
        "domain": "Data Structures", "duration_minutes": 30,
        "questions": [
            {"id":"Q001","text":"Time complexity of accessing an element by index in an array?","options":["O(n)","O(log n)","O(1)","O(n²)"],"correct":2},
            {"id":"Q002","text":"Which data structure uses LIFO ordering?","options":["Queue","Stack","Linked List","Heap"],"correct":1},
            {"id":"Q003","text":"What is the worst-case time complexity of binary search?","options":["O(n)","O(log n)","O(n log n)","O(1)"],"correct":1},
            {"id":"Q004","text":"Which of the following is NOT a linear data structure?","options":["Array","Queue","Tree","Stack"],"correct":2},
            {"id":"Q005","text":"What is the minimum number of nodes in a binary tree of height h?","options":["h","h+1","2^h","2h"],"correct":1},
            {"id":"Q006","text":"In a doubly linked list, each node contains how many pointers?","options":["1","2","3","4"],"correct":1},
            {"id":"Q007","text":"Which operation on a stack removes the top element?","options":["push","peek","pop","poll"],"correct":2},
            {"id":"Q008","text":"What is the time complexity of inserting into a hash table (average case)?","options":["O(n)","O(log n)","O(1)","O(n²)"],"correct":2},
            {"id":"Q009","text":"A deque supports insertion and deletion at:","options":["Only front","Only rear","Both front and rear","Neither"],"correct":2},
            {"id":"Q010","text":"Which traversal visits root, then left subtree, then right subtree?","options":["Inorder","Postorder","Preorder","Level order"],"correct":2},
            {"id":"Q011","text":"What is the space complexity of a singly linked list with n nodes?","options":["O(1)","O(log n)","O(n)","O(n²)"],"correct":2},
            {"id":"Q012","text":"Which data structure is used for BFS traversal?","options":["Stack","Queue","Priority Queue","Deque"],"correct":1},
            {"id":"Q013","text":"In a max-heap, the root node contains the:","options":["Minimum element","Maximum element","Median element","Random element"],"correct":1},
            {"id":"Q014","text":"What is the time complexity of finding minimum in a min-heap?","options":["O(n)","O(log n)","O(1)","O(n log n)"],"correct":2},
            {"id":"Q015","text":"Which structure allows O(1) amortized push and pop?","options":["Queue","Linked List","Dynamic Array","Binary Tree"],"correct":2},
            {"id":"Q016","text":"A circular linked list's last node points to:","options":["NULL","Itself","First node","Previous node"],"correct":2},
            {"id":"Q017","text":"Which hash collision resolution uses linked lists?","options":["Open Addressing","Chaining","Double Hashing","Linear Probing"],"correct":1},
            {"id":"Q018","text":"What is the height of a complete binary tree with n nodes?","options":["n","n/2","floor(log₂n)","n²"],"correct":2},
            {"id":"Q019","text":"Which data structure is ideal for implementing function call management?","options":["Queue","Stack","Array","Tree"],"correct":1},
            {"id":"Q020","text":"Inorder traversal of a BST gives elements in which order?","options":["Descending","Random","Ascending","Level order"],"correct":2},
        ]
    },
    {
        "quiz_id": "QZ002", "title": "Algorithms & Complexity",
        "domain": "Algorithms", "duration_minutes": 35,
        "questions": [
            {"id":"Q001","text":"Which algorithm has the best average-case time complexity for sorting?","options":["Bubble Sort","Insertion Sort","Merge Sort","Quick Sort"],"correct":3},
            {"id":"Q002","text":"Dynamic programming primarily exploits:","options":["Greedy choice","Overlapping subproblems","Divide only","Random sampling"],"correct":1},
            {"id":"Q003","text":"What is the time complexity of Dijkstra's algorithm with a binary heap?","options":["O(V²)","O(E log V)","O(VE)","O(E²)"],"correct":1},
            {"id":"Q004","text":"Which sorting algorithm is stable AND has O(n log n) worst case?","options":["Quick Sort","Heap Sort","Merge Sort","Shell Sort"],"correct":2},
            {"id":"Q005","text":"The Master Theorem applies to recurrences of the form:","options":["T(n) = T(n-1) + f(n)","T(n) = aT(n/b) + f(n)","T(n) = T(n/2) + T(n/3)","T(n) = nT(n-1)"],"correct":1},
            {"id":"Q006","text":"Which algorithm finds the shortest path in an unweighted graph?","options":["DFS","BFS","Dijkstra","Bellman-Ford"],"correct":1},
            {"id":"Q007","text":"What is the time complexity of Floyd-Warshall algorithm?","options":["O(V²)","O(V³)","O(E log V)","O(V²E)"],"correct":1},
            {"id":"Q008","text":"Kruskal's algorithm builds a minimum spanning tree by:","options":["Adding lightest edge that doesn't create a cycle","Removing heaviest edges","Starting from a vertex","Random selection"],"correct":0},
            {"id":"Q009","text":"Which problem is NOT NP-Complete?","options":["Travelling Salesman","3-SAT","Minimum Spanning Tree","Hamiltonian Cycle"],"correct":2},
            {"id":"Q010","text":"The space complexity of recursive Fibonacci without memoization is:","options":["O(1)","O(n)","O(2^n)","O(log n)"],"correct":1},
            {"id":"Q011","text":"Which divide-and-conquer algorithm sorts in O(n log n)?","options":["Selection Sort","Bubble Sort","Merge Sort","Counting Sort"],"correct":2},
            {"id":"Q012","text":"Amortized analysis measures:","options":["Worst single operation","Average over sequence of operations","Space usage","Best case performance"],"correct":1},
            {"id":"Q013","text":"Which algorithm is used for topological sorting?","options":["BFS only","DFS only","DFS or Kahn's algorithm","Dijkstra"],"correct":2},
            {"id":"Q014","text":"The knapsack problem with fractional items is solved by:","options":["Dynamic Programming","Greedy (ratio)","Backtracking","Branch and Bound"],"correct":1},
            {"id":"Q015","text":"What is the time complexity of Radix Sort?","options":["O(n log n)","O(n²)","O(nk) where k is digit count","O(n)"],"correct":2},
            {"id":"Q016","text":"Which data structure supports Prim's algorithm efficiently?","options":["Stack","Queue","Priority Queue","Hash Table"],"correct":2},
            {"id":"Q017","text":"Backtracking differs from brute force by:","options":["Being faster always","Pruning invalid paths early","Using dynamic programming","Running in polynomial time"],"correct":1},
            {"id":"Q018","text":"The longest common subsequence problem has time complexity:","options":["O(n)","O(n log n)","O(mn)","O(2^n)"],"correct":2},
            {"id":"Q019","text":"Which graph algorithm detects negative weight cycles?","options":["Dijkstra","BFS","Bellman-Ford","Floyd-Warshall"],"correct":2},
            {"id":"Q020","text":"The coin change problem (minimum coins) is best solved with:","options":["Greedy","Dynamic Programming","Backtracking","Divide and Conquer"],"correct":1},
        ]
    },
    {
        "quiz_id": "QZ003", "title": "Object-Oriented Programming",
        "domain": "OOP Concepts", "duration_minutes": 25,
        "questions": [
            {"id":"Q001","text":"Which OOP principle restricts direct access to object components?","options":["Inheritance","Polymorphism","Encapsulation","Abstraction"],"correct":2},
            {"id":"Q002","text":"Method overriding is an example of:","options":["Compile-time polymorphism","Runtime polymorphism","Encapsulation","Abstraction"],"correct":1},
            {"id":"Q003","text":"Which keyword prevents a class from being inherited in Java?","options":["static","abstract","final","private"],"correct":2},
            {"id":"Q004","text":"An abstract class CAN have:","options":["Only abstract methods","Only concrete methods","Both abstract and concrete methods","No methods at all"],"correct":2},
            {"id":"Q005","text":"What is the diamond problem in multiple inheritance?","options":["Memory corruption","Ambiguity in method resolution","Stack overflow","Null pointer exception"],"correct":1},
            {"id":"Q006","text":"Which design pattern ensures only one instance of a class exists?","options":["Factory","Observer","Singleton","Decorator"],"correct":2},
            {"id":"Q007","text":"Composition vs Inheritance: composition is preferred because:","options":["It is faster","It avoids tight coupling","It uses less memory","It is easier to write"],"correct":1},
            {"id":"Q008","text":"An interface in Java 8+ can contain:","options":["Only abstract methods","Abstract and default methods","Only static methods","No methods"],"correct":1},
            {"id":"Q009","text":"What does SOLID stand for? The 'S' is:","options":["Static Responsibility","Single Responsibility","Strong Responsibility","Simple Responsibility"],"correct":1},
            {"id":"Q010","text":"Which access modifier allows access only within the same class?","options":["protected","package-private","public","private"],"correct":3},
            {"id":"Q011","text":"Method overloading is resolved at:","options":["Runtime","Compile time","Load time","Link time"],"correct":1},
            {"id":"Q012","text":"Which concept hides implementation details and shows only functionality?","options":["Encapsulation","Inheritance","Abstraction","Polymorphism"],"correct":2},
            {"id":"Q013","text":"A constructor is called when:","options":["An object is destroyed","An object is created","A method is called","A class is loaded"],"correct":1},
            {"id":"Q014","text":"Which pattern defines a family of algorithms and makes them interchangeable?","options":["Observer","Strategy","Factory","Singleton"],"correct":1},
            {"id":"Q015","text":"Deep copy differs from shallow copy in that:","options":["It's faster","It copies nested object references too","It copies nested objects recursively","It only copies primitives"],"correct":2},
            {"id":"Q016","text":"In Python, 'self' refers to:","options":["The class itself","The parent class","The current instance","A static variable"],"correct":2},
            {"id":"Q017","text":"Which principle states 'program to an interface, not an implementation'?","options":["DRY","KISS","Dependency Inversion","Open-Closed"],"correct":2},
            {"id":"Q018","text":"The Observer pattern is also known as:","options":["Decorator pattern","Publish-Subscribe","Chain of Responsibility","Command pattern"],"correct":1},
            {"id":"Q019","text":"Garbage collection in Java runs on:","options":["Stack","Heap","Both","ROM"],"correct":1},
            {"id":"Q020","text":"Which is true about static methods?","options":["Can access instance variables","Cannot be overridden","Are inherited","All of the above"],"correct":1},
        ]
    },
    {
        "quiz_id": "QZ004", "title": "Database Management Systems",
        "domain": "DBMS", "duration_minutes": 30,
        "questions": [
            {"id":"Q001","text":"Which normal form eliminates transitive functional dependencies?","options":["1NF","2NF","3NF","BCNF"],"correct":2},
            {"id":"Q002","text":"ACID stands for:","options":["Atomicity Consistency Isolation Durability","Atomicity Concurrency Integrity Data","Access Control Indexing Durability","Availability Consistency Integrity Durability"],"correct":0},
            {"id":"Q003","text":"Which JOIN returns all rows from both tables?","options":["INNER JOIN","LEFT JOIN","RIGHT JOIN","FULL OUTER JOIN"],"correct":3},
            {"id":"Q004","text":"An index on a column improves:","options":["INSERT speed","UPDATE speed","SELECT speed","DELETE speed"],"correct":2},
            {"id":"Q005","text":"What does a PRIMARY KEY constraint enforce?","options":["Uniqueness only","Not NULL only","Both uniqueness and Not NULL","Foreign reference"],"correct":2},
            {"id":"Q006","text":"Which isolation level prevents dirty reads but allows non-repeatable reads?","options":["Read Uncommitted","Read Committed","Repeatable Read","Serializable"],"correct":1},
            {"id":"Q007","text":"The CAP theorem states a distributed system cannot guarantee all three of:","options":["Consistency Availability Partition tolerance","Concurrency Atomicity Performance","Caching Availability Persistence","Correctness Access Performance"],"correct":0},
            {"id":"Q008","text":"Which SQL command removes a table structure AND all data permanently?","options":["DELETE","TRUNCATE","DROP","REMOVE"],"correct":2},
            {"id":"Q009","text":"A foreign key constraint ensures:","options":["Uniqueness in child table","Values in child exist in parent","Not NULL values","Index creation"],"correct":1},
            {"id":"Q010","text":"Which aggregate function ignores NULL values?","options":["COUNT(*)","SUM","Both SUM and COUNT(*)","Neither"],"correct":1},
            {"id":"Q011","text":"What is a deadlock in DBMS?","options":["Server crash","Two transactions waiting for each other's locks","Table corruption","Index failure"],"correct":1},
            {"id":"Q012","text":"Which type of database is MongoDB?","options":["Relational","Document-oriented NoSQL","Column-family","Graph"],"correct":1},
            {"id":"Q013","text":"The HAVING clause filters:","options":["Individual rows","Grouped results","Joined tables","Subqueries"],"correct":1},
            {"id":"Q014","text":"Which normal form eliminates multi-valued dependencies?","options":["3NF","BCNF","4NF","5NF"],"correct":2},
            {"id":"Q015","text":"What does EXPLAIN do in SQL?","options":["Executes a query","Shows query execution plan","Documents schema","Validates constraints"],"correct":1},
            {"id":"Q016","text":"An ER diagram entity with weak existence depends on:","options":["A primary key","Another entity (owner)","An index","A stored procedure"],"correct":1},
            {"id":"Q017","text":"Which command commits changes and ends a transaction?","options":["END","COMMIT","SAVE","FINALIZE"],"correct":1},
            {"id":"Q018","text":"Sharding in databases refers to:","options":["Encrypting data","Horizontally partitioning data across nodes","Creating backups","Indexing columns"],"correct":1},
            {"id":"Q019","text":"Which SQL clause is evaluated AFTER GROUP BY?","options":["WHERE","FROM","HAVING","SELECT"],"correct":2},
            {"id":"Q020","text":"A view in SQL is:","options":["A physical table","A stored query presented as a virtual table","An index","A stored procedure"],"correct":1},
        ]
    },
    {
        "quiz_id": "QZ005", "title": "Operating Systems",
        "domain": "Operating Systems", "duration_minutes": 30,
        "questions": [
            {"id":"Q001","text":"Which scheduling algorithm may cause starvation?","options":["Round Robin","FCFS","Priority Scheduling","Multilevel Queue"],"correct":2},
            {"id":"Q002","text":"A deadlock requires which four conditions simultaneously?","options":["Mutual exclusion, Hold and wait, No preemption, Circular wait","Preemption, Sharing, Wait, Cycle","Mutual exclusion, Preemption, Sharing, Circular wait","Hold and wait, Release, No cycle, Preemption"],"correct":0},
            {"id":"Q003","text":"Virtual memory allows programs to use more memory than:","options":["CPU cache","Physical RAM","Hard disk","GPU memory"],"correct":1},
            {"id":"Q004","text":"A context switch involves saving and restoring:","options":["Only registers","Process Control Block (PCB)","Only stack","Only heap"],"correct":1},
            {"id":"Q005","text":"Which page replacement algorithm is optimal but impractical?","options":["FIFO","LRU","Optimal (Belady's)","Clock"],"correct":2},
            {"id":"Q006","text":"Thrashing occurs when:","options":["CPU is idle","Too much paging causes little useful work","Memory is unused","Process completes early"],"correct":1},
            {"id":"Q007","text":"A semaphore with initial value 1 acts as a:","options":["Barrier","Mutex","Monitor","Condition variable"],"correct":1},
            {"id":"Q008","text":"Which IPC mechanism allows multiple processes to share a memory region?","options":["Pipes","Shared Memory","Message Queues","Sockets"],"correct":1},
            {"id":"Q009","text":"The working set model addresses:","options":["CPU scheduling","Deadlock detection","Page fault reduction","File system organization"],"correct":2},
            {"id":"Q010","text":"Preemptive scheduling means:","options":["Process runs until blocked","OS can forcibly take CPU from a process","Only I/O causes switch","No context switches"],"correct":1},
            {"id":"Q011","text":"Which file allocation method suffers from external fragmentation?","options":["Contiguous","Linked","Indexed","FAT"],"correct":0},
            {"id":"Q012","text":"An interrupt is:","options":["A software bug","A signal to the CPU to handle an event","A memory error","A network packet"],"correct":1},
            {"id":"Q013","text":"Which kernel type runs most services in user space?","options":["Monolithic","Microkernel","Hybrid","Exokernel"],"correct":1},
            {"id":"Q014","text":"Copy-on-write is an optimization for:","options":["File reading","fork() system call","Thread creation","Memory allocation"],"correct":1},
            {"id":"Q015","text":"A race condition occurs when:","options":["Network fails","Two processes access shared data concurrently without sync","Disk is full","CPU overheats"],"correct":1},
            {"id":"Q016","text":"The Translation Lookaside Buffer (TLB) caches:","options":["Disk sectors","Page table entries","File descriptors","Process states"],"correct":1},
            {"id":"Q017","text":"Which scheduling is used in real-time systems?","options":["FCFS","Round Robin","Earliest Deadline First (EDF)","LIFO"],"correct":2},
            {"id":"Q018","text":"Banker's algorithm is used for:","options":["Memory allocation","Deadlock avoidance","Disk scheduling","Process creation"],"correct":1},
            {"id":"Q019","text":"In Unix, a zombie process is one that:","options":["Consumes 100% CPU","Has finished but parent hasn't called wait()","Has no memory","Is sleeping"],"correct":1},
            {"id":"Q020","text":"Which signal is sent by Ctrl+C in Linux?","options":["SIGKILL","SIGTERM","SIGINT","SIGHUP"],"correct":2},
        ]
    },
    {
        "quiz_id": "QZ006", "title": "Computer Networks",
        "domain": "Networking", "duration_minutes": 30,
        "questions": [
            {"id":"Q001","text":"Which layer of OSI model handles end-to-end communication?","options":["Network","Transport","Session","Data Link"],"correct":1},
            {"id":"Q002","text":"TCP differs from UDP primarily in providing:","options":["Speed","Reliability and ordering","Multicast","Smaller headers"],"correct":1},
            {"id":"Q003","text":"What does DNS resolve?","options":["IP to MAC","Domain names to IP addresses","MAC to IP","Port to service"],"correct":1},
            {"id":"Q004","text":"The three-way handshake in TCP is:","options":["SYN, ACK, FIN","SYN, SYN-ACK, ACK","SYN, RST, ACK","ACK, SYN, FIN"],"correct":1},
            {"id":"Q005","text":"Which protocol assigns IP addresses dynamically?","options":["DNS","ARP","DHCP","ICMP"],"correct":2},
            {"id":"Q006","text":"A subnet mask of 255.255.255.0 means how many host bits?","options":["8","16","24","32"],"correct":0},
            {"id":"Q007","text":"HTTPS uses which port by default?","options":["80","21","443","22"],"correct":2},
            {"id":"Q008","text":"Which routing protocol uses Dijkstra's algorithm internally?","options":["RIP","OSPF","BGP","EIGRP"],"correct":1},
            {"id":"Q009","text":"ARP resolves:","options":["Domain to IP","IP to MAC address","Port to process","URL to path"],"correct":1},
            {"id":"Q010","text":"What is the maximum segment size (MSS) related to?","options":["MTU","TTL","RTT","ACK"],"correct":0},
            {"id":"Q011","text":"Which is a connection-oriented protocol?","options":["UDP","ICMP","TCP","ARP"],"correct":2},
            {"id":"Q012","text":"Congestion control in TCP is handled by:","options":["Slow start and AIMD","Fixed window","ACK only","Timer only"],"correct":0},
            {"id":"Q013","text":"What does TTL in an IP packet prevent?","options":["Packet corruption","Infinite routing loops","Duplicate packets","Packet reordering"],"correct":1},
            {"id":"Q014","text":"Which layer adds MAC addresses to frames?","options":["Network","Transport","Data Link","Physical"],"correct":2},
            {"id":"Q015","text":"NAT (Network Address Translation) allows:","options":["Multiple devices share one public IP","Faster routing","Encrypted traffic","Guaranteed delivery"],"correct":0},
            {"id":"Q016","text":"Ping uses which protocol?","options":["TCP","UDP","ICMP","ARP"],"correct":2},
            {"id":"Q017","text":"Which topology has all nodes connected to a central hub?","options":["Ring","Mesh","Bus","Star"],"correct":3},
            {"id":"Q018","text":"SSL/TLS operates at which layer?","options":["Network","Transport","Application-Transport boundary","Data Link"],"correct":2},
            {"id":"Q019","text":"Which protocol is used for email retrieval?","options":["SMTP","FTP","IMAP","HTTP"],"correct":2},
            {"id":"Q020","text":"Flow control in TCP prevents:","options":["Network congestion","Sender overwhelming receiver buffer","Packet loss in transit","Routing errors"],"correct":1},
        ]
    },
    {
        "quiz_id": "QZ007", "title": "Machine Learning Basics",
        "domain": "Machine Learning", "duration_minutes": 35,
        "questions": [
            {"id":"Q001","text":"Overfitting occurs when a model:","options":["Performs well on training and test data","Performs well on training but poorly on test","Performs poorly on both","Has too few parameters"],"correct":1},
            {"id":"Q002","text":"Which technique reduces overfitting by adding a penalty term?","options":["Dropout","Regularization","Batch normalization","Data augmentation"],"correct":1},
            {"id":"Q003","text":"K-Means clustering requires choosing K beforehand — this is a:","options":["Strength","Weakness","Security feature","Hyperparameter"],"correct":3},
            {"id":"Q004","text":"The sigmoid function outputs values in range:","options":["(-∞, ∞)","[0, 1]","[-1, 1]","(0, ∞)"],"correct":1},
            {"id":"Q005","text":"Which metric is best for imbalanced classification datasets?","options":["Accuracy","F1-Score","MSE","R²"],"correct":1},
            {"id":"Q006","text":"Random Forest reduces variance by:","options":["Using one deep tree","Averaging predictions of many trees","Training on full dataset","Using linear models"],"correct":1},
            {"id":"Q007","text":"Gradient descent updates weights by moving in the direction of:","options":["Gradient","Negative gradient","Second derivative","Random direction"],"correct":1},
            {"id":"Q008","text":"Which algorithm is used for dimensionality reduction?","options":["KNN","SVM","PCA","Naive Bayes"],"correct":2},
            {"id":"Q009","text":"Cross-validation helps estimate:","options":["Training error","Generalization error","Gradient","Learning rate"],"correct":1},
            {"id":"Q010","text":"The kernel trick in SVM allows:","options":["Faster training","Working in higher-dimensional space implicitly","Reducing features","Handling missing data"],"correct":1},
            {"id":"Q011","text":"Which loss function is used for regression?","options":["Cross-entropy","Hinge loss","Mean Squared Error","Log loss"],"correct":2},
            {"id":"Q012","text":"Bagging differs from Boosting in that bagging:","options":["Trains models sequentially","Trains models in parallel","Weights samples","Uses only one model"],"correct":1},
            {"id":"Q013","text":"What is a hyperparameter?","options":["A learned model parameter","A parameter set before training","An output neuron","A training sample"],"correct":1},
            {"id":"Q014","text":"Which activation function solves the vanishing gradient problem in deep networks?","options":["Sigmoid","Tanh","ReLU","Softmax"],"correct":2},
            {"id":"Q015","text":"Transfer learning uses:","options":["A model trained on similar tasks","A completely new model","Random weights","Linear regression"],"correct":0},
            {"id":"Q016","text":"The ROC curve plots:","options":["Precision vs Recall","True Positive Rate vs False Positive Rate","Loss vs Epochs","Accuracy vs Training size"],"correct":1},
            {"id":"Q017","text":"Naive Bayes assumes features are:","options":["Correlated","Conditionally independent","Normally distributed","Binary"],"correct":1},
            {"id":"Q018","text":"Which is an unsupervised learning algorithm?","options":["Linear Regression","KNN","DBSCAN","Random Forest"],"correct":2},
            {"id":"Q019","text":"Batch gradient descent updates weights:","options":["After each sample","After each mini-batch","After entire dataset","Randomly"],"correct":2},
            {"id":"Q020","text":"Which regularization adds absolute values of weights to the loss?","options":["L2 (Ridge)","L1 (Lasso)","Elastic Net","Dropout"],"correct":1},
        ]
    },
    {
        "quiz_id": "QZ008", "title": "Web Development",
        "domain": "Web Technologies", "duration_minutes": 25,
        "questions": [
            {"id":"Q001","text":"Which HTTP method is idempotent AND safe?","options":["POST","PUT","DELETE","GET"],"correct":3},
            {"id":"Q002","text":"What does REST stand for?","options":["Remote Execution State Transfer","Representational State Transfer","Relational Entity Service Transfer","Remote State Technology"],"correct":1},
            {"id":"Q003","text":"Which CSS property creates a new stacking context?","options":["color","margin","z-index with position","display:block"],"correct":2},
            {"id":"Q004","text":"JavaScript's event loop processes tasks from:","options":["Stack","Call Stack then Microtask queue then Task queue","Only one queue","Heap"],"correct":1},
            {"id":"Q005","text":"JWT (JSON Web Token) consists of:","options":["Header only","Header and Payload","Header, Payload, Signature","Payload and Signature"],"correct":2},
            {"id":"Q006","text":"Which HTTP status code means 'Resource not found'?","options":["200","301","404","500"],"correct":2},
            {"id":"Q007","text":"CORS stands for:","options":["Cross-Origin Resource Sharing","Client Object Request System","Content Object Resource Sharing","Cross-Object Resource State"],"correct":0},
            {"id":"Q008","text":"In React, the Virtual DOM:","options":["Directly modifies HTML","Is an in-memory representation for diffing","Replaces CSS","Handles routing"],"correct":1},
            {"id":"Q009","text":"Which is a CSS flexbox property?","options":["grid-template","z-index","justify-content","float"],"correct":2},
            {"id":"Q010","text":"WebSockets differ from HTTP by providing:","options":["Stateless communication","Full-duplex persistent connection","Faster GET requests","Better caching"],"correct":1},
            {"id":"Q011","text":"OAuth 2.0 is primarily used for:","options":["Authentication","Authorization","Encryption","Hashing"],"correct":1},
            {"id":"Q012","text":"Which hook in React runs after every render?","options":["useState","useCallback","useEffect","useMemo"],"correct":2},
            {"id":"Q013","text":"SQL injection is prevented by:","options":["Strong passwords","Parameterized queries","HTTPS","Minification"],"correct":1},
            {"id":"Q014","text":"Which protocol does HTTPS use for encryption?","options":["SSL 2.0","TLS","WPA2","RSA directly"],"correct":1},
            {"id":"Q015","text":"A CDN (Content Delivery Network) improves:","options":["Server processing speed","Database queries","Content delivery latency","Code quality"],"correct":2},
            {"id":"Q016","text":"GraphQL differs from REST by allowing clients to:","options":["Use any HTTP method","Request exactly the data needed","Bypass authentication","Use binary protocol"],"correct":1},
            {"id":"Q017","text":"Service workers enable:","options":["Server-side rendering","Offline web app functionality","Database access","CSS animations"],"correct":1},
            {"id":"Q018","text":"The DOCTYPE declaration:","options":["Defines database schema","Tells browser which HTML version to use","Encrypts the page","Loads CSS"],"correct":1},
            {"id":"Q019","text":"Which design pattern does Redux implement?","options":["Observer","Flux/Event Sourcing","Singleton","Factory"],"correct":1},
            {"id":"Q020","text":"HTTP/2 improves over HTTP/1.1 by supporting:","options":["Encryption only","Multiplexing multiple streams over one connection","Larger headers","POST only"],"correct":1},
        ]
    },
    {
        "quiz_id": "QZ009", "title": "Cybersecurity Fundamentals",
        "domain": "Cybersecurity", "duration_minutes": 30,
        "questions": [
            {"id":"Q001","text":"A Man-in-the-Middle attack intercepts communication between:","options":["Server and database","Two communicating parties","Client and DNS","Browser and OS"],"correct":1},
            {"id":"Q002","text":"Which hashing algorithm is currently considered most secure?","options":["MD5","SHA-1","SHA-256","CRC32"],"correct":2},
            {"id":"Q003","text":"Symmetric encryption uses:","options":["Two different keys","The same key for encryption and decryption","Public key infrastructure","Certificates"],"correct":1},
            {"id":"Q004","text":"SQL injection is classified as:","options":["Network attack","Input validation vulnerability","Physical attack","Social engineering"],"correct":1},
            {"id":"Q005","text":"Two-factor authentication combines:","options":["Two passwords","Something you know and something you have/are","Two biometrics","Two security questions"],"correct":1},
            {"id":"Q006","text":"A firewall operates at which OSI layers primarily?","options":["Only Layer 1","Layers 3-4 (and Layer 7 for WAF)","Only Layer 7","Layers 1-2"],"correct":1},
            {"id":"Q007","text":"Phishing attacks primarily exploit:","options":["Software vulnerabilities","Human psychology","Hardware flaws","Network protocols"],"correct":1},
            {"id":"Q008","text":"Which principle means 'give only minimum necessary access'?","options":["Defense in depth","Least privilege","Zero trust","Need to know"],"correct":1},
            {"id":"Q009","text":"A buffer overflow attack overwrites:","options":["Database records","Memory beyond allocated buffer","Network packets","File permissions"],"correct":1},
            {"id":"Q010","text":"RSA is an example of:","options":["Symmetric encryption","Asymmetric (public-key) encryption","Hashing","Steganography"],"correct":1},
            {"id":"Q011","text":"OWASP Top 10 is a list of:","options":["Best security frameworks","Most critical web application security risks","Certified tools","Security standards"],"correct":1},
            {"id":"Q012","text":"A DDoS attack aims to:","options":["Steal data","Make a service unavailable by overwhelming it","Install malware","Decrypt traffic"],"correct":1},
            {"id":"Q013","text":"Cross-Site Scripting (XSS) injects:","options":["SQL queries","Malicious scripts into web pages","Packets into network","Code into OS"],"correct":1},
            {"id":"Q014","text":"Digital certificates are issued by:","options":["End users","Certificate Authorities (CA)","ISPs","Browser vendors"],"correct":1},
            {"id":"Q015","text":"Salting a password hash prevents:","options":["Brute force","Rainbow table attacks","SQL injection","MITM attacks"],"correct":1},
            {"id":"Q016","text":"Which is an example of a zero-day vulnerability?","options":["Known unpatched bug","Unknown flaw with no available patch","Old malware","Social engineering"],"correct":1},
            {"id":"Q017","text":"Penetration testing is:","options":["Illegal hacking","Authorized simulated attack to find vulnerabilities","Network monitoring","Password resetting"],"correct":1},
            {"id":"Q018","text":"The CIA triad in security stands for:","options":["Central Intelligence Agency","Confidentiality Integrity Availability","Control Identity Access","Cryptography Integration Authentication"],"correct":1},
            {"id":"Q019","text":"HTTPS prevents which attack most directly?","options":["SQL injection","XSS","Man-in-the-Middle (eavesdropping)","Phishing"],"correct":2},
            {"id":"Q020","text":"Which authentication method uses behavioral patterns?","options":["Password","OTP","Biometric","Behavioral biometrics"],"correct":3},
        ]
    },
    {
        "quiz_id": "QZ010", "title": "Software Engineering Principles",
        "domain": "Software Engineering", "duration_minutes": 25,
        "questions": [
            {"id":"Q001","text":"Which Agile ceremony reviews completed work with stakeholders?","options":["Daily Standup","Sprint Planning","Sprint Review","Retrospective"],"correct":2},
            {"id":"Q002","text":"Test-Driven Development (TDD) requires writing tests:","options":["After implementation","Before implementation","At the end of the sprint","Never"],"correct":1},
            {"id":"Q003","text":"The DRY principle stands for:","options":["Don't Repeat Yourself","Do Refactor Yearly","Design Reusable Yield","Dynamic Resource Yielding"],"correct":0},
            {"id":"Q004","text":"Continuous Integration means:","options":["Merging code changes frequently with automated testing","Deploying to production every hour","Writing tests after development","Using a single server"],"correct":0},
            {"id":"Q005","text":"A Git pull request is used for:","options":["Downloading code","Requesting code review before merging","Deleting a branch","Running tests"],"correct":1},
            {"id":"Q006","text":"Which UML diagram shows system behavior over time?","options":["Class diagram","Use case diagram","Sequence diagram","Component diagram"],"correct":2},
            {"id":"Q007","text":"Code refactoring means:","options":["Adding new features","Fixing bugs","Improving code structure without changing behavior","Rewriting from scratch"],"correct":2},
            {"id":"Q008","text":"The KISS principle advises:","options":["Keep It Secret Secure","Keep It Simple Stupid","Key Integration with Secure Systems","Keep Iterating with Small Steps"],"correct":1},
            {"id":"Q009","text":"Technical debt refers to:","options":["Financial cost of servers","Cost of quick fixes that require future refactoring","Number of bugs","Lines of code"],"correct":1},
            {"id":"Q010","text":"Which version control concept allows parallel development?","options":["Commit","Tag","Branch","Fork"],"correct":2},
            {"id":"Q011","text":"The Waterfall model requires each phase to:","options":["Overlap with the next","Complete fully before the next begins","Run in parallel","Be skipped if time-pressed"],"correct":1},
            {"id":"Q012","text":"A microservices architecture decomposes applications into:","options":["Large monolithic services","Small independently deployable services","Only two services","Layered modules"],"correct":1},
            {"id":"Q013","text":"Code review primarily aims to:","options":["Slow down development","Find bugs and improve code quality","Satisfy managers","Generate documentation"],"correct":1},
            {"id":"Q014","text":"Which testing type verifies individual units in isolation?","options":["Integration testing","System testing","Unit testing","Acceptance testing"],"correct":2},
            {"id":"Q015","text":"DevOps bridges the gap between:","options":["Frontend and Backend","Development and Operations","Testing and Deployment","Design and Coding"],"correct":1},
            {"id":"Q016","text":"The Open-Closed Principle states software should be:","options":["Open for modification only","Closed for everything","Open for extension, closed for modification","Open for both"],"correct":2},
            {"id":"Q017","text":"A Scrum sprint typically lasts:","options":["1 day","1 week to 4 weeks","3 months","6 months"],"correct":1},
            {"id":"Q018","text":"Which metric measures how many defects are found per lines of code?","options":["Velocity","Defect density","Burn-down rate","Coverage"],"correct":1},
            {"id":"Q019","text":"Infrastructure as Code (IaC) means:","options":["Writing code on physical servers","Managing infrastructure via code and version control","Running code without infrastructure","Coding hardware"],"correct":1},
            {"id":"Q020","text":"Which design principle suggests high-level modules should not depend on low-level modules?","options":["Single Responsibility","Open-Closed","Liskov Substitution","Dependency Inversion"],"correct":3},
        ]
    },
]

# Expiry dates for quizzes (days from now)
QUIZ_EXPIRY_DAYS = [7, 14, 5, 21, 10, 3, 18, 12, 25, 8]

# ─── DB SETUP ─────────────────────────────────────────────────────────────────

def get_db():
    conn = sqlite3.connect(DB_PATH, timeout=30, check_same_thread=False)
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    conn.row_factory = sqlite3.Row
    return conn

def hash_pw(pw):
    return hashlib.sha256(pw.encode()).hexdigest()

def init_db():
    conn = get_db()
    c = conn.cursor()
    c.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            user_id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL CHECK(role IN ('student','instructor')),
            instructor_id TEXT,
            created_at TEXT DEFAULT (datetime('now'))
        );
        CREATE TABLE IF NOT EXISTS quizzes (
            quiz_id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            domain TEXT NOT NULL,
            duration_minutes INTEGER NOT NULL,
            questions_json TEXT NOT NULL,
            expires_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS quiz_assignments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            quiz_id TEXT NOT NULL,
            student_id TEXT NOT NULL,
            assigned_at TEXT DEFAULT (datetime('now')),
            FOREIGN KEY(quiz_id) REFERENCES quizzes(quiz_id),
            FOREIGN KEY(student_id) REFERENCES users(user_id),
            UNIQUE(quiz_id, student_id)
        );
        CREATE TABLE IF NOT EXISTS quiz_attempts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            quiz_id TEXT NOT NULL,
            student_id TEXT NOT NULL,
            score INTEGER DEFAULT 0,
            total INTEGER DEFAULT 0,
            completed_at TEXT,
            FOREIGN KEY(quiz_id) REFERENCES quizzes(quiz_id)
        );
        CREATE TABLE IF NOT EXISTS interactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id TEXT NOT NULL,
            quiz_id TEXT NOT NULL,
            question_id TEXT NOT NULL,
            answer_given TEXT,
            is_correct INTEGER NOT NULL,
            time_taken_seconds REAL NOT NULL,
            retry_count INTEGER DEFAULT 0,
            created_at TEXT DEFAULT (datetime('now')),
            FOREIGN KEY(student_id) REFERENCES users(user_id)
        );
        CREATE TABLE IF NOT EXISTS drift_scores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id TEXT NOT NULL,
            quiz_id TEXT NOT NULL,
            drift_score REAL NOT NULL,
            drift_label TEXT NOT NULL,
            isolation_forest_score REAL,
            random_forest_score REAL,
            adwin_detected INTEGER DEFAULT 0,
            acc_recent REAL,
            avg_time_recent REAL,
            calculated_at TEXT DEFAULT (datetime('now')),
            FOREIGN KEY(student_id) REFERENCES users(user_id)
        );
        CREATE TABLE IF NOT EXISTS alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id TEXT NOT NULL,
            instructor_id TEXT NOT NULL,
            quiz_id TEXT NOT NULL,
            drift_score REAL NOT NULL,
            message TEXT NOT NULL,
            is_read INTEGER DEFAULT 0,
            triggered_at TEXT DEFAULT (datetime('now')),
            FOREIGN KEY(student_id) REFERENCES users(user_id)
        );
    """)
    conn.commit()

    # Seed users
    for u in INSTRUCTORS:
        try:
            c.execute("INSERT INTO users(user_id,name,email,password_hash,role) VALUES(?,?,?,?,?)",
                      (u["user_id"], u["name"], u["email"], hash_pw(u["password"]), "instructor"))
        except sqlite3.IntegrityError:
            pass
    for u in STUDENTS:
        try:
            c.execute("INSERT INTO users(user_id,name,email,password_hash,role,instructor_id) VALUES(?,?,?,?,?,?)",
                      (u["user_id"], u["name"], u["email"], hash_pw(u["password"]), "student", u["instructor_id"]))
        except sqlite3.IntegrityError:
            pass

    # Seed quizzes
    from datetime import timedelta
    now = datetime.now(timezone.utc)
    for i, qz in enumerate(QUIZZES):
        exp = (now + timedelta(days=QUIZ_EXPIRY_DAYS[i])).strftime("%Y-%m-%dT%H:%M:%SZ")
        try:
            c.execute("INSERT INTO quizzes(quiz_id,title,domain,duration_minutes,questions_json,expires_at) VALUES(?,?,?,?,?,?)",
                      (qz["quiz_id"], qz["title"], qz["domain"], qz["duration_minutes"],
                       json.dumps(qz["questions"]), exp))
        except sqlite3.IntegrityError:
            pass

    # Assign all quizzes to all students
    rows = c.execute("SELECT user_id FROM users WHERE role='student'").fetchall()
    for row in rows:
        for qz in QUIZZES:
            try:
                c.execute("INSERT INTO quiz_assignments(quiz_id,student_id) VALUES(?,?)",
                          (qz["quiz_id"], row["user_id"]))
            except sqlite3.IntegrityError:
                pass

    # Seed some mock drift scores for all students
    seed_mock_drift(c, conn)
    conn.commit()
    conn.close()

def seed_mock_drift(c, conn):
    """Generate realistic drift history for demo students."""
    rows = c.execute("SELECT user_id, instructor_id FROM users WHERE role='student'").fetchall()
    existing = c.execute("SELECT COUNT(*) as cnt FROM drift_scores").fetchone()["cnt"]
    if existing > 0:
        return

    from datetime import timedelta
    now = datetime.now(timezone.utc)
    drift_profiles = {
        "STU0000001": 0.78, "STU0000002": 0.52, "STU0000003": 0.18,
        "STU0000004": 0.65, "STU0000005": 0.31, "STU0000006": 0.87,
        "STU0000007": 0.42, "STU0000008": 0.22, "STU0000009": 0.71,
        "STU0000010": 0.45, "STU0000011": 0.29, "STU0000012": 0.60,
    }
    for row in rows:
        sid = row["user_id"]
        ins = row["instructor_id"]
        base_score = drift_profiles.get(sid, 0.4)
        for day in range(14):
            ds = max(0, min(1, base_score - 0.3 + day * (base_score / 14) + (random.random() - 0.5) * 0.08))
            label = "Significant Drift" if ds >= 0.7 else "Early Warning" if ds >= 0.4 else "Stable"
            if_score = max(0, min(1, ds + (random.random()-0.5)*0.1))
            rf_score = max(0, min(1, ds + (random.random()-0.5)*0.1))
            adwin = 1 if ds >= 0.65 else 0
            ts = (now - timedelta(days=13-day)).strftime("%Y-%m-%dT%H:%M:%SZ")
            c.execute("""INSERT INTO drift_scores(student_id,quiz_id,drift_score,drift_label,
                         isolation_forest_score,random_forest_score,adwin_detected,
                         acc_recent,avg_time_recent,calculated_at)
                         VALUES(?,?,?,?,?,?,?,?,?,?)""",
                      (sid, "QZ001", ds, label, if_score, rf_score, adwin,
                       max(0.1, 1-ds-random.random()*0.1),
                       max(5, 300 - ds*250 + random.random()*20), ts))
            if ds >= 0.7 and day == 13:
                c.execute("""INSERT INTO alerts(student_id,instructor_id,quiz_id,drift_score,message,triggered_at)
                             VALUES(?,?,?,?,?,?)""",
                          (sid, ins, "QZ001", ds,
                           f"Critical drift detected for student {sid} (score: {ds:.3f}). Immediate intervention recommended.", ts))

# ─── DRIFT ENGINE ─────────────────────────────────────────────────────────────

def compute_drift(interactions):
    """Pure-Python drift computation (no sklearn)."""
    if len(interactions) < 3:
        return None
    n = len(interactions)
    times = [x["time_taken_seconds"] for x in interactions]
    correct = [x["is_correct"] for x in interactions]
    retries = [x["retry_count"] for x in interactions]
    window = min(10, n)
    recent = interactions[-window:]
    acc_recent = sum(r["is_correct"] for r in recent) / window
    avg_time_recent = sum(r["time_taken_seconds"] for r in recent) / window
    acc_all = sum(correct) / n
    acc_drop = max(0, acc_all - acc_recent)
    avg_time_all = sum(times) / n
    time_ratio = avg_time_all / max(1, avg_time_recent)
    answers = [x.get("answer_given","A") for x in recent]
    freq = {a: answers.count(a)/len(answers) for a in set(answers)}
    entropy = -sum(p * math.log2(p+1e-9) for p in freq.values()) / 2.0
    retry_recent = sum(r["retry_count"] for r in recent) / window

    # Simulated model scores
    if_score = min(1, max(0, (1-acc_recent)*0.5 + (1-min(1,avg_time_recent/120))*0.3 + entropy*0.2))
    rf_score = min(1, max(0, acc_drop*0.6 + (time_ratio-1)*0.15 + entropy*0.25))
    adwin = 1 if (acc_drop > 0.3 or time_ratio > 5) else 0
    ensemble = 0.35 * rf_score + 0.35 * if_score + 0.30 * adwin
    label = "Significant Drift" if ensemble >= 0.7 else "Early Warning" if ensemble >= 0.4 else "Stable"
    return {
        "drift_score": round(ensemble, 4),
        "drift_label": label,
        "isolation_forest_score": round(if_score, 4),
        "random_forest_score": round(rf_score, 4),
        "adwin_detected": adwin,
        "acc_recent": round(acc_recent, 4),
        "avg_time_recent": round(avg_time_recent, 2),
        "acc_drop": round(acc_drop, 4),
        "time_ratio": round(time_ratio, 4),
        "entropy": round(entropy, 4),
        "retry_recent": round(retry_recent, 4),
    }

# ─── REQUEST HANDLER ──────────────────────────────────────────────────────────

lock = threading.Lock()

class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        print(f"[{datetime.now().strftime('%H:%M:%S')}] {fmt % args}")

    def send_json(self, data, status=200):
        body = json.dumps(data, default=str).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type,X-User-Id,X-User-Role")
        self.send_header("Access-Control-Allow-Methods", "GET,POST,OPTIONS")
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type,X-User-Id,X-User-Role")
        self.send_header("Access-Control-Allow-Methods", "GET,POST,OPTIONS")
        self.end_headers()

    def read_body(self):
        length = int(self.headers.get("Content-Length", 0))
        return json.loads(self.rfile.read(length)) if length else {}

    def get_session(self):
        uid = self.headers.get("X-User-Id", "")
        role = self.headers.get("X-User-Role", "")
        return uid, role

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path.rstrip("/")
        qs = parse_qs(parsed.query)
        uid, role = self.get_session()

        try:
            if path == "/health":
                self.send_json({"status": "ok", "version": "2.0"})

            elif path == "/quizzes/assigned":
                # Student sees their assigned quizzes
                if not uid:
                    return self.send_json({"error": "Unauthorized"}, 403)
                with lock:
                    conn = get_db()
                    rows = conn.execute("""
                        SELECT q.quiz_id, q.title, q.domain, q.duration_minutes, q.expires_at,
                               qa.assigned_at,
                               (SELECT completed_at FROM quiz_attempts WHERE quiz_id=q.quiz_id AND student_id=? ORDER BY id DESC LIMIT 1) as completed_at,
                               (SELECT score FROM quiz_attempts WHERE quiz_id=q.quiz_id AND student_id=? ORDER BY id DESC LIMIT 1) as last_score
                        FROM quiz_assignments qa
                        JOIN quizzes q ON q.quiz_id=qa.quiz_id
                        WHERE qa.student_id=?
                        ORDER BY q.expires_at ASC
                    """, (uid, uid, uid)).fetchall()
                    conn.close()
                quizzes = []
                for r in rows:
                    quizzes.append({
                        "quiz_id": r["quiz_id"], "title": r["title"],
                        "domain": r["domain"], "duration_minutes": r["duration_minutes"],
                        "expires_at": r["expires_at"], "assigned_at": r["assigned_at"],
                        "completed_at": r["completed_at"], "last_score": r["last_score"],
                    })
                self.send_json({"quizzes": quizzes})

            elif path.startswith("/quizzes/") and "/questions" in path:
                # Get questions for a quiz
                quiz_id = path.split("/")[2]
                with lock:
                    conn = get_db()
                    row = conn.execute("SELECT questions_json FROM quizzes WHERE quiz_id=?", (quiz_id,)).fetchone()
                    conn.close()
                if not row:
                    return self.send_json({"error": "Not found"}, 404)
                questions = json.loads(row["questions_json"])
                # Don't expose correct answers to students
                if role == "student":
                    questions = [{k:v for k,v in q.items() if k != "correct"} for q in questions]
                self.send_json({"questions": questions})

            elif path.startswith("/drift/"):
                parts = path.split("/")
                if len(parts) == 3:
                    sid = parts[2]
                    with lock:
                        conn = get_db()
                        row = conn.execute("""SELECT * FROM drift_scores WHERE student_id=? 
                                           ORDER BY calculated_at DESC LIMIT 1""", (sid,)).fetchone()
                        user = conn.execute("SELECT name FROM users WHERE user_id=?", (sid,)).fetchone()
                        conn.close()
                    if row:
                        self.send_json({
                            "student_id": sid,
                            "name": user["name"] if user else sid,
                            "drift_score": row["drift_score"],
                            "drift_label": row["drift_label"],
                            "details": {
                                "isolation_forest_score": row["isolation_forest_score"],
                                "random_forest_score": row["random_forest_score"],
                                "adwin_detected": bool(row["adwin_detected"]),
                                "features": {
                                    "accuracy_recent": row["acc_recent"],
                                    "avg_time_recent": row["avg_time_recent"],
                                }
                            }
                        })
                    else:
                        self.send_json({"student_id": sid, "drift_score": 0.0, "drift_label": "Stable", "details": {}})
                elif len(parts) == 4 and parts[2] == "class":
                    # All students for instructor
                    with lock:
                        conn = get_db()
                        students = conn.execute("SELECT user_id, name FROM users WHERE role='student' AND instructor_id=?", (uid,)).fetchall()
                        result = []
                        for s in students:
                            row = conn.execute("""SELECT * FROM drift_scores WHERE student_id=? 
                                               ORDER BY calculated_at DESC LIMIT 1""", (s["user_id"],)).fetchone()
                            result.append({
                                "student_id": s["user_id"],
                                "name": s["name"],
                                "drift_score": row["drift_score"] if row else 0.0,
                                "drift_label": row["drift_label"] if row else "Stable",
                                "details": {
                                    "isolation_forest_score": row["isolation_forest_score"] if row else 0,
                                    "random_forest_score": row["random_forest_score"] if row else 0,
                                    "adwin_detected": bool(row["adwin_detected"]) if row else False,
                                    "features": {
                                        "accuracy_recent": row["acc_recent"] if row else 0,
                                        "avg_time_recent": row["avg_time_recent"] if row else 0,
                                    }
                                } if row else {}
                            })
                        conn.close()
                    self.send_json({"students": result})
                else:
                    self.send_json({"error": "Not found"}, 404)

            elif path.startswith("/history/"):
                sid = path.split("/")[2]
                with lock:
                    conn = get_db()
                    rows = conn.execute("""SELECT drift_score, drift_label, calculated_at 
                                        FROM drift_scores WHERE student_id=? 
                                        ORDER BY calculated_at ASC""", (sid,)).fetchall()
                    conn.close()
                self.send_json({"history": [dict(r) for r in rows]})

            elif path.startswith("/alerts/"):
                ins_id = path.split("/")[2]
                with lock:
                    conn = get_db()
                    rows = conn.execute("""
                        SELECT a.*, u.name as student_name 
                        FROM alerts a JOIN users u ON u.user_id=a.student_id
                        WHERE a.instructor_id=? ORDER BY a.triggered_at DESC LIMIT 50
                    """, (ins_id,)).fetchall()
                    conn.close()
                self.send_json({"alerts": [dict(r) for r in rows]})

            elif path == "/students":
                # Get students for instructor
                with lock:
                    conn = get_db()
                    rows = conn.execute("""
                        SELECT u.user_id, u.name, u.email,
                               (SELECT drift_score FROM drift_scores WHERE student_id=u.user_id ORDER BY calculated_at DESC LIMIT 1) as drift_score,
                               (SELECT drift_label FROM drift_scores WHERE student_id=u.user_id ORDER BY calculated_at DESC LIMIT 1) as drift_label
                        FROM users u WHERE u.role='student' AND u.instructor_id=?
                    """, (uid,)).fetchall()
                    conn.close()
                self.send_json({"students": [dict(r) for r in rows]})

            else:
                self.send_json({"error": "Not found"}, 404)

        except Exception as e:
            print(f"GET error: {e}")
            import traceback; traceback.print_exc()
            self.send_json({"error": str(e)}, 500)

    def do_POST(self):
        parsed = urlparse(self.path)
        path = parsed.path.rstrip("/")
        uid, role = self.get_session()

        try:
            body = self.read_body()

            if path == "/auth/login":
                user_id = body.get("user_id", "").strip()
                password = body.get("password", "")
                with lock:
                    conn = get_db()
                    row = conn.execute("SELECT * FROM users WHERE user_id=?", (user_id,)).fetchone()
                    conn.close()
                if not row or row["password_hash"] != hash_pw(password):
                    return self.send_json({"error": "Invalid credentials"}, 401)
                self.send_json({
                    "token": row["user_id"],
                    "user_id": row["user_id"],
                    "name": row["name"],
                    "role": row["role"],
                    "instructor_id": row["instructor_id"],
                })

            elif path == "/auth/register":
                user_id = body.get("user_id", "").strip()
                name = body.get("name", "").strip()
                email = body.get("email", "").strip()
                password = body.get("password", "")
                role_new = body.get("role", "student")
                ins_id = body.get("instructor_id")

                # Validate 10-digit ID
                if not user_id or len(user_id) != 10:
                    return self.send_json({"error": "User ID must be exactly 10 characters"}, 400)
                if role_new == "instructor" and not user_id.startswith("INS"):
                    return self.send_json({"error": "Instructor ID must start with INS"}, 400)
                if role_new == "student" and not user_id.startswith("STU"):
                    return self.send_json({"error": "Student ID must start with STU"}, 400)

                try:
                    with lock:
                        conn = get_db()
                        conn.execute("""INSERT INTO users(user_id,name,email,password_hash,role,instructor_id)
                                       VALUES(?,?,?,?,?,?)""",
                                     (user_id, name, email, hash_pw(password), role_new, ins_id))
                        # Assign all quizzes to new student
                        if role_new == "student":
                            for qz in QUIZZES:
                                try:
                                    conn.execute("INSERT INTO quiz_assignments(quiz_id,student_id) VALUES(?,?)",
                                                 (qz["quiz_id"], user_id))
                                except: pass
                        conn.commit()
                        conn.close()
                    self.send_json({"success": True, "user_id": user_id})
                except sqlite3.IntegrityError as e:
                    self.send_json({"error": "User ID or email already exists"}, 409)

            elif path == "/interactions/log":
                student_id = body.get("student_id") or uid
                quiz_id = body.get("quiz_id", "QZ001")
                question_id = body.get("question_id", "Q001")
                answer_given = body.get("answer_given", "A")
                is_correct = int(body.get("is_correct", 0))
                time_taken = float(body.get("time_taken_seconds", 30))
                retry_count = int(body.get("retry_count", 0))

                with lock:
                    conn = get_db()
                    conn.execute("""INSERT INTO interactions(student_id,quiz_id,question_id,answer_given,
                                   is_correct,time_taken_seconds,retry_count)
                                   VALUES(?,?,?,?,?,?,?)""",
                                 (student_id, quiz_id, question_id, answer_given,
                                  is_correct, time_taken, retry_count))
                    conn.commit()
                    rows = conn.execute("""SELECT * FROM interactions WHERE student_id=? AND quiz_id=?
                                        ORDER BY created_at ASC""", (student_id, quiz_id)).fetchall()
                    interactions = [dict(r) for r in rows]
                    conn.close()

                drift = compute_drift(interactions)
                if drift:
                    with lock:
                        conn = get_db()
                        conn.execute("""INSERT INTO drift_scores(student_id,quiz_id,drift_score,drift_label,
                                       isolation_forest_score,random_forest_score,adwin_detected,
                                       acc_recent,avg_time_recent)
                                       VALUES(?,?,?,?,?,?,?,?,?)""",
                                     (student_id, quiz_id, drift["drift_score"], drift["drift_label"],
                                      drift["isolation_forest_score"], drift["random_forest_score"],
                                      drift["adwin_detected"], drift["acc_recent"], drift["avg_time_recent"]))
                        if drift["drift_score"] >= 0.7:
                            user = conn.execute("SELECT instructor_id FROM users WHERE user_id=?", (student_id,)).fetchone()
                            if user and user["instructor_id"]:
                                conn.execute("""INSERT INTO alerts(student_id,instructor_id,quiz_id,drift_score,message)
                                               VALUES(?,?,?,?,?)""",
                                             (student_id, user["instructor_id"], quiz_id, drift["drift_score"],
                                              f"Significant drift detected (score: {drift['drift_score']:.3f}). Immediate review recommended."))
                        conn.commit()
                        conn.close()
                self.send_json({"success": True, "drift": drift})

            elif path.startswith("/quiz/complete"):
                student_id = body.get("student_id") or uid
                quiz_id = body.get("quiz_id", "QZ001")
                score = int(body.get("score", 0))
                total = int(body.get("total", 20))
                with lock:
                    conn = get_db()
                    conn.execute("""INSERT INTO quiz_attempts(quiz_id,student_id,score,total,completed_at)
                                   VALUES(?,?,?,?,datetime('now'))""",
                                 (quiz_id, student_id, score, total))
                    conn.commit()
                    conn.close()
                self.send_json({"success": True})

            else:
                self.send_json({"error": "Not found"}, 404)

        except Exception as e:
            print(f"POST error: {e}")
            import traceback; traceback.print_exc()
            self.send_json({"error": str(e)}, 500)


if __name__ == "__main__":
    print("Initializing DriftLens database...")
    init_db()
    print(f"Database ready at: {os.path.abspath(DB_PATH)}")
    host, port = "0.0.0.0", 8000
    server = HTTPServer((host, port), Handler)
    print(f"\n{'='*50}")
    print(f"  DriftLens API Server Running")
    print(f"  http://localhost:{port}")
    print(f"{'='*50}")
    print(f"\n  Instructor IDs: INS0000001 / INS0000002")
    print(f"  Passwords:      Priya@2025 / Arjun@2025")
    print(f"\n  Student IDs:    STU0000001 through STU0000012")
    print(f"  Example:        STU0000001 / Aanya@2025")
    print(f"\n  Press Ctrl+C to stop\n")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
