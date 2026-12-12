<img width="2560" height="1600" alt="Call TimeOUT" src="https://github.com/user-attachments/assets/429ce54e-48ec-4ce6-a35c-9bb378d51d49" />

# calltimeout

**short desc**  
my girlfriend and I sleep call almost every night and I would wake up with a dead laptop right next to me. This would at times be a hassle for me, especially if I'm running late for class. After a year of doing so, I noticed that this is taking a hit to my MacBook’s battery life.  

This little program will hopefully reduce battery drain and eliminate the need to charge my laptop in the morning. Do note: this is just a small project I made to make my life more convenient and to learn python again. Feel free to mess around :D

**Commands**  
```python calltimeout.py start 10m --sleep```  
run timer for 10 minutes; auto sleep afterwards  
```python calltimeout.py start 10m```  
run timer for 10 minutes w/o auto sleep  
```python calltimeout.py status```  
check timer progress  
```command+C```  
cancel timer  

time options: [nums]s,[nums]m, [nums]h ; seconds, minutes, hours  
  
**v0.4**
- updated existing functionalities
- improved architecture and error handling

**v0.3 (complete)**
- Added automatic sleep functionality

**v0.2 (complete)**
- Added macOS notification functionality

**v0.1 (complete)**
- Implemented duration parsing
- Added a countdown timer
- Added Discord running-state detection
- Added functionality to close Discord automatically
- Added main function and program entry point
