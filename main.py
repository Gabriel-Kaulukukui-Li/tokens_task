#Usage:
#python main.py ID percStay minCorrect

#log format:
#[trialNumber, init trial time, dots start moving time, end of trial time, button pressed time, dots on targets, decision made at dot n, dots remaining, choice, trial type,correct choice]

import pygame
from pygame.locals import *
from pygame.color import * 
from math import pi
import numpy as np
import time 
import sys
import random
import os
import pandas as pd

pygame.init()
myfont = pygame.font.SysFont("monospace", 30)
myfont2 = pygame.font.SysFont("monospace", 50)
pygame.mouse.set_cursor(*pygame.cursors.broken_x)

#size = (1200, 600)
size = (1920, 1080)
screen = pygame.display.set_mode((size), pygame.FULLSCREEN) 
pygame.mouse.set_visible(1)

FPS = 60 # frames per second setting
fpsClock = pygame.time.Clock()
fpsClock.tick(FPS)

correctTrials=0

logArray = []
logDots=[]
logTrials = []
logMouse = []

#Targets setup
screen_width, screen_height = pygame.display.Info().current_w, pygame.display.Info().current_h
target_width=60
target_offset=250
#config_center=[screen_width/2-target_width/2,screen_height/2-target_width/2, target_width,circ_scale*target_width] #posx,posy,width,height
center_pos=[int(screen_width/2),int(screen_height/2)] #posx,posy,width,height
right_pos=[int(screen_width/2+target_offset),int(screen_height/2)]
left_pos=[int(screen_width/2-target_offset),int(screen_height/2)]


#For RT baseline: N_DOTS=1,  TimeToSelect=5
#For Tokens Expe: N_DOTS=15, TimeToSelect=0
N_DOTS=13

AMBIGUOUS=0
EASY=1
BIASFOR=2
BIASAGAINST=3
RANDOM_=4

LEFT=1
MIDDLE=2
RIGHT=3

PAUSE_=1
NOPAUSE=0

TimeToSelect=3


dots=[]
dotsTimes=[]
rad_all=[]
ang_all=[]
dest_all=[]
mp=[]
mouseposXArray=[]
mouseposYArray=[]
mousepostimeArray=[]
timesLog=[]
codesLog=[]
timesArray=[]
codesArray=[]
mouseposXLog=[]
mouseposYLog=[]
mousetimeLog=[]
sizemouse=[]

startTrialTime=0.2
ITITime=0.5
initTime=0

dotsSize=5

expState=100
initBlock=True
bDots=False
bTargets=True
bExitStart=False
exitStartSaved=False

gTarget=-1
rTarget=-1
seldot=-1
choiceMade=-1
selTime=-1
profile_trial=[]
pause_trial=[]
correctChoice=-1
trialNumber=1
kindOfTrial=-1
endTrial=0
sTarget=False
expDone=False
startMovingDot=-1
startTime=-1
exitTime=-1
startExpTime=3
startCountDown=-1
pStay=0
clabel=0

block_number=1

mButtonPressed=False
mouse_enabled=False

clock = pygame.time.Clock()
UPDAE_CAPTION = pygame.USEREVENT + 1
UPDAE_GAME = pygame.USEREVENT + 2
FRAME_PER_MS=15
pygame.time.set_timer(UPDAE_GAME, FRAME_PER_MS)
pygame.time.set_timer(UPDAE_CAPTION, 100)
fps=100
nn=0

n_offset=1.3

profile_alltrials=[]
pause_alltrials=[]
correctChoice_alltrials=[]
pause_dur_alltrials=[]
pause_onset_alltrials=[]

iProfTrial=0

MOV_ON=False;
DotsTrialMovTime=0.2
DotsPostTrialMovTime=0.02
DotsMovStartTime=0
PauseTrialTime=0.3
pauseOnset=0
pauseOnsetTime=0
prepare2respondTime=0

onset_saved=False
offset_saved=False
central_circle_off=False
time_to_select=False

dotsSpeed=200/FRAME_PER_MS

GREEN=(0,255,0)
RED=(255,0,0)
WHITE=(255,255,255)

ellipse_width=5
minCorrectTrials=0

seq_tokens=[]

file_path='data/'

class Dots():
	def __init__(self, color,dotsSize,speed):
		self.dotsSize=dotsSize

		rad=np.random.uniform(0,target_width-self.dotsSize-ellipse_width)
		ang=np.random.uniform(-np.pi,np.pi)
		self.pos=np.sum([[rad*np.cos(ang), rad*np.sin(ang)],[center_pos[0], center_pos[1]]],axis=0)
		self.color = color
		self.speed=speed
		self.redraw=True
		
	def jump2target(self,target_dest):
		global rad_all,ang_all,dest_all
		rad=np.random.uniform(0,target_width-self.dotsSize-ellipse_width)
		ang=np.random.uniform(-np.pi,np.pi)
		while ((rad in rad_all) ==True and (ang in ang_all) ==True and (target_dest in dest_all) ==True) and (rad_all.index(rad) == ang_all.index(ang) and dest_all.index(target_dest) == ang_all.index(ang)):
			rad=np.random.uniform(0,target_width-self.dotsSize-ellipse_width)
			ang=np.random.uniform(-np.pi,np.pi)
		rad_all.append(rad)
		ang_all.append(ang)
		dest_all.append(target_dest)
		if target_dest==LEFT:			
			self.dest_pos=np.sum([[rad*np.cos(ang), rad*np.sin(ang)],[left_pos[0], left_pos[1]]],axis=0)
		elif target_dest==RIGHT:
			self.dest_pos=np.sum([[rad*np.cos(ang), rad*np.sin(ang)],[right_pos[0], right_pos[1]]],axis=0)
		self.pos[0]=self.dest_pos[0]
		self.pos[1]=self.dest_pos[1]		

	def draw(self):	
		if self.redraw==True:
			pygame.draw.circle(screen, self.color, (int(self.pos[0]),int(self.pos[1])), self.dotsSize,0)

def update():
	global expState, initTime,dots,profile_trial,pause_trial,nn,trialNumber,initTime,kindOfTrial,endTrial,bDots,sTarget,gTarget,rTarget,expDone, pStay
	global correctTrials,minCorrectTrials,startExpTime,startCountDown,mButtonPressed, bTargets, DotsTrialMovTime, DotsPostTrialMovTime, correctChoice, prepare2jumpTime
	global initTime,selTime, choiceMade, seldot, bExitStart,exitStartSaved, exitTime, time_to_select, prepare2respondTime
	global pauseOnset, pauseOnsetTime, onset_saved, offset_saved, TimeToSelect, central_circle_off

	if mouse_enabled == True:
		mousep=pygame.mouse.get_pos()

	if expState==100:
			getTrialProfile()			
			expState=0

	if expState==0:
		if mouse_enabled == True:
			if np.sqrt((mousep[0]-center_pos[0])*(mousep[0]-center_pos[0])+(mousep[1]-center_pos[1])*(mousep[1]-center_pos[1])) < target_width:
				expState=1		

	if expState==1: #prepare trial
		initTime = time.time()
		write2array(21,time.time()-initTime)
		write2array(500+correctChoice,time.time()-initTime)
		write2array(900+kindOfTrial,time.time()-initTime)
		write2array(40,time.time()-initTime)
		bTargets=True
		onset_saved=False
		offset_saved=False
		central_circle_off=False
		time_to_select=False
		dots=[]
		for dd in range(N_DOTS):
			dots.append(Dots([255,0,0],dotsSize,dotsSpeed))
		nn=0
		bDots=True
		prepare2jumpTime=time.time()

		write2array(800+pause_trial,time.time()-initTime)
		write2array(850+int(PauseTrialTime*100),time.time()-initTime)
		if pause_trial==NOPAUSE:			
			expState=2
			write2array(811,0)
			write2array(812,0)
		else:
			pauseOnsetTime=0
			expState=5

	if expState==2: #no pause trial
		if mouse_enabled == True:
			save_cursor_pos(mousep)		
			choiceMade=checkEvents(mousep)
		
		if sTarget==False:			
			if nn <= N_DOTS: #len(profile_trial):											
				countDown = DotsTrialMovTime - (time.time() - prepare2jumpTime)
				if countDown<0:					
					if nn>0:
						r=np.random.uniform(0,1)			
						if r > pStay:
							dots[nn-1].redraw=False
					
					if nn < N_DOTS:
						dots[nn].jump2target(profile_trial[nn])
						prepare2jumpTime=time.time()
						write2array(100*profile_trial[nn]+nn+1,time.time()-initTime)
					else: 
						prepare2respondTime = time.time()
					nn=nn+1						
			else:				
				central_circle_off=True
				countDown = TimeToSelect - (time.time() - prepare2respondTime)
				if countDown<0:						
					expState=3 #subject did not select anything
				else:
					time_to_select=True
		else:
			selTime=time.time()	
			expState=3			

		if bExitStart==True and exitStartSaved==False:
			exitTime=time.time()
			seldot=nn;
			exitStartSaved=True	

	if expState==3:
		if mouse_enabled == True:
			save_cursor_pos(mousep)
		
		if nn < N_DOTS: #len(profile_trial):
			write2array(62, time.time()-initTime) #early response			
			write2array(1000*profile_trial[nn]+nn+1,time.time()-initTime)
			nn=nn+1
		else:
			write2array(50,exitTime-initTime)
			write2array(51,selTime-initTime)
			write2array(200+choiceMade,selTime-initTime)
			write2array(400+seldot,selTime-initTime)			
			
			if correctChoice==choiceMade:
				write2array(60,selTime-initTime)				
			else:
				write2array(61,selTime-initTime)
			
			expState=4
			endTrial=time.time()

	if expState==4:
		countDown = ITITime - (time.time() - endTrial)
		if countDown<0:
			write2log()			
			trialNumber=trialNumber+1 
			if correctTrials < minCorrectTrials:
				expState = 100
				initVars()		
			else:
				expDone=True

	if expState==5: #pause trial
		if mouse_enabled == True:
			save_cursor_pos(mousep)		
			choiceMade=checkEvents(mousep)

		if sTarget==False:
			if nn <= N_DOTS: #len(profile_trial):
				countDown = DotsTrialMovTime - (time.time() - prepare2jumpTime)
				if countDown<0:					
					if nn>0:
						r=np.random.uniform(0,1)			
						if r > pStay:
							dots[nn-1].redraw=False

					if nn==int(pauseOnset):
						if pauseOnsetTime > 0:
							countDown2=PauseTrialTime - (time.time()-pauseOnsetTime)	
							if countDown2<0:
								dots[nn].jump2target(profile_trial[nn])
								prepare2jumpTime=time.time()
								write2array(812,time.time()-initTime)
								offset_saved=True
								write2array(100*profile_trial[nn]+nn+1,time.time()-initTime)
								nn=nn+1
						else:
							pauseOnsetTime=time.time()
							write2array(811,time.time()-initTime)
							onset_saved=True
					
					else:
						if nn < N_DOTS:
							dots[nn].jump2target(profile_trial[nn])
							prepare2jumpTime=time.time()
							write2array(100*profile_trial[nn]+nn+1,time.time()-initTime)
						else:
							prepare2respondTime=time.time()
						nn=nn+1						
			else:			
				central_circle_off=True				
				countDown = TimeToSelect - (time.time() - prepare2respondTime)
				if countDown<0:	
					expState=3 #subject did not select anything
				else:
					time_to_select=True
		else:
			selTime=time.time()	
			expState=3
			if onset_saved==False:
				write2array(811,0)
			if offset_saved==False:
				write2array(812,0)

		if bExitStart==True and exitStartSaved==False:
			exitTime=time.time()
			seldot=nn;
			exitStartSaved=True

def draw():
	global bDots, bTargets, gTarget,rTarget, GREEN, RED, initBlock, myfont,myfont2, clabel,center_pos
	screen.fill((0,0,0))

	if bDots==True:
		for dd in dots:
			dd.draw()

	if bTargets==True:	
		printTargets()	

def printTargets():
	global gTarget,rTarget,ellipse_width,central_circle_off
	if gTarget >0:
		if gTarget==1:			
			pygame.draw.circle(screen, GREEN, left_pos, target_width, ellipse_width)
			pygame.draw.circle(screen, WHITE, right_pos, target_width, ellipse_width)
		elif gTarget==3:
			pygame.draw.circle(screen, WHITE, left_pos, target_width, ellipse_width)
			pygame.draw.circle(screen, GREEN, right_pos, target_width, ellipse_width)
	
	elif rTarget >0:
		if rTarget==1:
			pygame.draw.circle(screen, RED, left_pos, target_width, ellipse_width)
			pygame.draw.circle(screen, WHITE, right_pos, target_width, ellipse_width)
		elif rTarget==3:
			pygame.draw.circle(screen, WHITE, left_pos, target_width, ellipse_width)
			pygame.draw.circle(screen, RED, right_pos, target_width, ellipse_width)
	elif central_circle_off == True:
		pygame.draw.circle(screen, WHITE, left_pos, target_width, ellipse_width)
		pygame.draw.circle(screen, WHITE, right_pos, target_width, ellipse_width)
	else:
		#print(left_pos," ", target_width, " ", ellipse_width)
		pygame.draw.circle(screen, WHITE, left_pos, target_width, ellipse_width)
		pygame.draw.circle(screen, WHITE, right_pos, target_width, ellipse_width)
		pygame.draw.circle(screen, WHITE, center_pos, target_width, ellipse_width)
def changeColorToGreen():
	pygame.draw.circle(screen, GREEN, center_pos, target_width, ellipse_width)

def initTrialProfile():
	global profile_alltrials, pause_alltrials, pause_dur_alltrials, pause_onset_alltrials, minCorrectTrials
	global seq_tokens, correctChoice_alltrials, block_number
	
	task_data = pd.read_csv("sequences_with_profiles.csv",sep=",")
	iblock=np.where(task_data['block']==block_number)[0]
	totalsize=len(iblock)

	profile_alltrials=np.array(task_data['Trial_cond'][iblock])
	pause_alltrials=np.zeros(len(iblock))
	pause_dur_alltrials=np.zeros(len(iblock))
	pause_onset_alltrials=np.zeros(len(iblock))
	
	#change the index so that it starts from 0 when keeping the value
	ipause=np.where(task_data['pause_duration']!='none')[0]
	ipause=np.intersect1d(iblock,ipause)

	ipause_0index=ipause-iblock[0]
	pause_alltrials[ipause_0index]=1

	pause_dur_alltrials[ipause_0index]=task_data['pause_duration'][ipause]
	pause_dur_alltrials=np.array(pause_dur_alltrials)
	pause_dur_alltrials.astype(int)	

	pause_onset_alltrials[ipause_0index]=task_data['token_after_pause'].iloc[ipause].str.replace('Token','').astype(int) - 1
	pause_onset_alltrials=np.array(pause_onset_alltrials)
	pause_onset_alltrials.astype(int)	

	correctChoice_alltrials=task_data['Correct'][iblock]
	correctChoice_alltrials=np.array(correctChoice_alltrials)

	seq_tokens=np.empty((totalsize,N_DOTS))
	seq_tokens[:] = np.nan

	for k in range(totalsize):
		for token_nb in range(N_DOTS):
			if task_data["Token"+str(token_nb+1)][iblock[k]] ==0:
				seq_tokens[k,token_nb]=3
			else:
				seq_tokens[k,token_nb]=task_data["Token"+str(token_nb+1)][iblock[k]] 
		if correctChoice_alltrials[k]==0:
			correctChoice_alltrials[k]=3

	shuffler = np.random.permutation(len(profile_alltrials))
	profile_alltrials = profile_alltrials[shuffler]
	pause_alltrials = pause_alltrials[shuffler]
	pause_dur_alltrials = pause_dur_alltrials[shuffler]	
	pause_onset_alltrials = pause_onset_alltrials[shuffler]
	seq_tokens = seq_tokens[shuffler,:]
	correctChoice_alltrials=correctChoice_alltrials[shuffler]

def getTrialProfile():
	global correctChoice, profile_trial,pause_trial, kindOfTrial,profile_alltrials,pause_alltrials,pause_dur_alltrials,pause_onset_alltrials
	global iProfTrial,trialNumber, seq_tokens, correctChoice_alltrials,PauseTrialTime, pauseOnset

	iProfTrial=np.mod(trialNumber-1,len(profile_alltrials))
	
	if np.mod(iProfTrial,len(profile_alltrials))==0:
		initTrialProfile()

	if profile_alltrials[iProfTrial]=='gap_3_correct':
		kindOfTrial=2
	elif profile_alltrials[iProfTrial]=='gap_3_incorrect':
		kindOfTrial=3
	elif profile_alltrials[iProfTrial]=='base_3_correct':
		kindOfTrial=4
	elif profile_alltrials[iProfTrial]=='base_3_incorrect':
		kindOfTrial=5
	elif profile_alltrials[iProfTrial]=='gap_6_correct':
		kindOfTrial=6
	elif profile_alltrials[iProfTrial]=='gap_6_incorrect':
		kindOfTrial=7
	elif profile_alltrials[iProfTrial]=='base_6_correct':
		kindOfTrial=8
	elif profile_alltrials[iProfTrial]=='base_6_incorrect':
		kindOfTrial=9
	elif profile_alltrials[iProfTrial]=='gap_9_correct':
		kindOfTrial=10
	elif profile_alltrials[iProfTrial]=='gap_9_incorrect':
		kindOfTrial=11
	elif profile_alltrials[iProfTrial]=='base_9_correct':
		kindOfTrial=12
	elif profile_alltrials[iProfTrial]=='base_9_incorrect':
		kindOfTrial=13
	elif profile_alltrials[iProfTrial]=='random':
		kindOfTrial=14

	pause_trial=pause_alltrials[iProfTrial]	
	correctChoice=correctChoice_alltrials[iProfTrial]
	PauseTrialTime=int(pause_dur_alltrials[iProfTrial])/1000
	pauseOnset=pause_onset_alltrials[iProfTrial]

	if N_DOTS > 1:
		profile_trial=seq_tokens[iProfTrial,:]
	else:
		kindOfTrial=RANDOM_
		for i in range(N_DOTS):	
			r=np.random.randint(0,2)
			if r==0: profile_trial.append(LEFT)
			elif r==1: profile_trial.append(RIGHT)

def checkEvents(mp):
	global correctChoice,sTarget,rTarget,gTarget,correctTrials,bExitStart
	
	mouseb=-1
	if np.sqrt((mp[0]-right_pos[0])*(mp[0]-right_pos[0])+(mp[1]-right_pos[1])*(mp[1]-right_pos[1])) < target_width: #Right selection
		mouseb=RIGHT
	elif np.sqrt((mp[0]-left_pos[0])*(mp[0]-left_pos[0])+(mp[1]-left_pos[1])*(mp[1]-left_pos[1])) < target_width: #Left selection
		mouseb=LEFT
	
	if mouseb > 0:
		sTarget=True
		if mouseb==correctChoice:
			gTarget=mouseb
			correctTrials=correctTrials+1
		else:
			rTarget=mouseb	

	if np.sqrt((mp[0]-center_pos[0])*(mp[0]-center_pos[0])+(mp[1]-center_pos[1])*(mp[1]-center_pos[1])) > target_width: #Right selection
		bExitStart=True

	return mouseb

def save_cursor_pos(mousep):
	global mouseposXArray,mouseposYArray,mousepostimeArray
	mouseposXArray.append(mousep[0])
	mouseposYArray.append(mousep[1])
	mousepostimeArray.append(time.time()-initTime)

def write2array(code,tcode):
	global timesArray, codesArray
	codesArray.append(code)	
	timesArray.append(tcode)

def write2log():
	global timesArray, codesArray,mouseposXArray,mouseposYArray,mousepostimeArray,timesLog,codesLog,mouseposXLog,mouseposYLog,mousetimeLog,sizemouse	

	timesLog.append(timesArray)
	codesLog.append(codesArray)	
	mouseposXLog.append(mouseposXArray)
	mouseposYLog.append(mouseposYArray)
	mousetimeLog.append(mousepostimeArray)
	sizemouse.append(len(mouseposXArray))

def initVars():
	global bDots, gTarget, rTarget, sTarget, bExitStart, exitStartSaved, exitTime, seldot, timesArray, codesArray, mouseposXArray, mouseposYArray, mousepostimeArray
	bDots=False
	gTarget=-1
	rTarget=-1
	sTarget=False
	bExitStart=False
	exitStartSaved=False	
	exitTime=-1	
	seldot=-1					
	timesArray=[]
	codesArray=[]
	mouseposXArray=[]
	mouseposYArray=[]
	mousepostimeArray=[]		
		
def save_data(logfileName):
	global timesLog,codesLog,mouseposXLog,mouseposYLog,mousetimeLog, sizemouse, file_path
	print("Saving data...")

	np.savetxt(file_path+'tcodes'+logfileName+'.out', timesLog, delimiter=' ')
	np.savetxt(file_path+'codes'+logfileName+'.out', codesLog, delimiter=' ')	

	for i in range(0,len(mouseposXLog)):
		if len(mouseposXLog[i]) < max(sizemouse):
			for j in range(len(mouseposXLog[i]),max(sizemouse)):
				mouseposXLog[i].append(-1)
				mouseposYLog[i].append(-1)
				mousetimeLog[i].append(-1)

	np.savetxt(file_path+'mouseX'+logfileName+'.out', mouseposXLog, delimiter=' ')	
	np.savetxt(file_path+'mouseY'+logfileName+'.out', mouseposYLog, delimiter=' ')	
	np.savetxt(file_path+'tmouse'+logfileName+'.out', mousetimeLog, delimiter=' ')	
	
	print(file_path+'tcodes'+logfileName)
	print(file_path+'codes'+logfileName)
	print(file_path+'mouse'+logfileName)
	print("Data saved")

def main(logfileName,minCorrect,b_number):
	global sTarget,minCorrectTrials,initBlock,profile_alltrials, pause_alltrials,n_offset,file_path,block_number, choiceMade
	global correctChoice, correctTrials, gTarget, rTarget, expState, time_to_select
	minCorrectTrials=int(minCorrect)
	profile_alltrials=[0 for i in range(0,int(minCorrectTrials*n_offset))]
	pause_alltrials=[0 for i in range(0,int(minCorrectTrials*n_offset))]
	block_number=int(b_number)

	directory = os.path.dirname(file_path)
	if not os.path.exists(directory):
		os.makedirs(directory)

	while expDone==False:
		for e in pygame.event.get():
			if e.type == pygame.QUIT:
				save_data(logfileName)
				pygame.quit()
				sys.exit()
			elif e.type == UPDAE_CAPTION:
				pygame.display.set_caption("FPS: {0:0.2f}".
				format(clock.get_fps()))            
			elif e.type == UPDAE_GAME:
				update()
				clock.tick(fps)				
			if (e.type == KEYDOWN):
				#print(e.type, " ", KEYDOWN, " ", e.key, " ", pygame.K_f)
				if e.key == pygame.K_f:
					if screen.get_flags() & FULLSCREEN:
						pygame.display.set_mode(size)
					else:
						pygame.display.set_mode(size, FULLSCREEN)
				if e.key == pygame.K_q:
					save_data(logfileName)
					pygame.quit()
					sys.exit()	

				if e.key == pygame.K_LEFT:
					if time_to_select == True:
						choiceMade = LEFT
						sTarget = True
						if choiceMade==correctChoice:
							gTarget=choiceMade
							correctTrials=correctTrials+1
						else:
							rTarget=choiceMade	
				if e.key == pygame.K_RIGHT:
					if time_to_select == True:
						choiceMade = RIGHT
						sTarget = True
						if choiceMade==correctChoice:
							gTarget=choiceMade
							correctTrials=correctTrials+1
						else:
							rTarget=choiceMade

				if e.key == pygame.K_SPACE:
					if expState==0:
						expState=1

			
		draw()
		pygame.display.update()
		
	save_data(logfileName)
	pygame.quit()

if __name__ == '__main__':
	if len(sys.argv) < 4:
		pygame.quit()
		sys.exit("ERROR: [USAGE] python main.py [ID] [correctTrials] [block_number (1-4)]")
	elif (int(sys.argv[3])<1) | (int(sys.argv[3])>4):
		pygame.quit()
		sys.exit("ERROR: block_number must be an integer between 1 and 4")
	else:
		main(sys.argv[1],sys.argv[2],sys.argv[3])
	sys.exit()
