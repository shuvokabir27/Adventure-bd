import numpy as np,math
def sd(az,el):a,e=map(math.radians,(az,el));return (math.sin(a)*math.cos(e),math.sin(e),-math.cos(a)*math.cos(e))
L=dict(
 day=dict(sky='day',sunD=sd(215,50),sunC=(2.55,2.32,1.95),ambZ=(.52,.64,.86),ambH=(.52,.55,.58),ambG=(.36,.33,.26),fogC=(.62,.78,.97),glowC=(.25,.2,.12),fogD=1/9000.,seaD=(.035,.20,.27),seaS=(.20,.40,.36),ex=.50,sat=1.0),
 day2=dict(sky='day2',sunD=sd(150,42),sunC=(2.6,2.30,1.85),ambZ=(.52,.64,.86),ambH=(.52,.55,.58),ambG=(.36,.33,.26),fogC=(.62,.78,.97),glowC=(.25,.2,.12),fogD=1/9000.,seaD=(.035,.20,.27),seaS=(.20,.40,.36),ex=.50,sat=1.0),
 sunrise=dict(sky='sunrise',sunD=sd(118,7),sunC=(2.6,1.45,.66),ambZ=(.50,.50,.62),ambH=(.60,.48,.44),ambG=(.30,.24,.20),tint=(1.05,.95,1.02),fogC=(.95,.60,.52),glowC=(1.1,.55,.18),fogD=1/5200.,seaD=(.06,.15,.21),seaS=(.24,.30,.28),ex=.48,sat=1.18),
 sunset=dict(sky='sunset',sunD=sd(242,6),sunC=(2.8,1.35,.48),ambZ=(.48,.44,.58),ambH=(.64,.46,.38),ambG=(.32,.23,.18),tint=(1.10,.93,.78),fogC=(1.0,.50,.24),glowC=(1.4,.60,.14),fogD=1/5200.,seaD=(.05,.15,.25),seaS=(.26,.28,.27),ex=.53,sat=1.12),
 dusk=dict(sky='dusk',sunD=sd(250,3),sunC=(.10,.10,.18),ambZ=(.055,.075,.17),ambH=(.075,.075,.13),ambG=(.06,.05,.05),fogC=(.10,.11,.21),glowC=(.45,.18,.08),fogD=1/4200.,seaD=(.03,.07,.12),seaS=(.08,.12,.14),ex=1.35,night=1.,sat=1.15),
 rain=dict(sky='rain',sunD=sd(200,55),sunC=(.42,.45,.48),ambZ=(.72,.78,.84),ambH=(.60,.65,.69),ambG=(.30,.31,.30),fogC=(.58,.64,.69),glowC=(0,0,0),fogD=1/420.,seaD=(.08,.14,.17),seaS=(.2,.25,.25),ex=.72,sat=1.06))
