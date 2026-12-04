##--------------------------------------------------------------------------
##
## ScriptName : boolCleaner
## Author     : Joe Wu
## URL        : http://im3djoe.com
## LastUpdate : 2023/04/07
##            : clean up nasty point after boolean
## Version    : 1.0  First version for public test
##            
## Other Note : test in maya 2023.3 windows
##
## Install    : copy and paste script into a python tab in maya script editor
##--------------------------------------------------------------------------


import maya.cmds as mc
import math
import maya.mel as mel
import maya.OpenMayaUI as omui
import maya.OpenMaya as om

def boolDispRedOff():
    cleanList = ['boolDispRedDo*','boolCamDistanc*','BoolRedDotLaye*']
    for l in cleanList:
        if mc.objExists(l):
            mc.delete(l)
    mc.floatSliderGrp("boolCleanRDotSize", e=1, en=0)
    
def getCurrentCam():
    view = omui.M3dView.active3dView()
    cam = om.MDagPath()
    view.getCamera(cam)
    camPath = cam.fullPathName()
    cameraTrans = mc.listRelatives(camPath,type='transform',p=True)
    return cameraTrans

def boolCleanUpdateRdotSize():
    chechState = mc.checkBox('boolCleanShowDot',q=1,value=1) 
    if chechState == 1:
        if mc.objExists('boolDispRedDot'):
            newV = mc.floatSliderGrp("boolCleanRDotSize",q=1, value=1)
            mc.setAttr('polySphere1.radius',(0.01*newV))


def boolCleanToogleRdot():
    global boolYellowList
    global boolRedList
    chechState = mc.checkBox('boolCleanShowDot',q=1,value=1) 
    if chechState == 1:
        currentSel = mc.ls(sl=1)
        boolCV = mc.filterExpand(sm=31)
        boolFace = mc.filterExpand(sm=34)
        boolDispRedOn()
        boolCleanUpdateRdotSize()  
        if boolCV:
            meshName = boolCV[0].split('.')[0]
            mel.eval('doMenuComponentSelectionExt("' + meshName + '", "vertex", 0);')
        elif boolFace:
            meshName = boolFace[0].split('.')[0]
            mel.eval('doMenuComponentSelectionExt("' + meshName + '", "facet", 0);')
        else:
            mc.select(currentSel)
        mc.floatSliderGrp("boolCleanRDotSize", e=1, en=1)
    else:
        boolDispRedOff()
    boolCleanSide = mc.checkBox('boolCleanSide',q=1,v=1) 
    if(boolCleanSide == 1):
        mc.select(boolYellowList)
    else:
        mc.select(boolRedList)

    
def boolDispRedOn():
    global sourceListLib
    global targetListLib
    if len(sourceListLib) > 0 and len(targetListLib) > 0:
        boolCleanSide = mc.checkBox('boolCleanSide',q=1,v=1) 
        if(boolCleanSide == 0):
            toDOList = targetListLib
        else:
            toDOList = sourceListLib
        if toDOList:
            cleanList = ['boolDispRedDo*','boolCamDistanc*','BoolRedDotLaye*']
            for l in cleanList:
                if mc.objExists(l):
                    mc.delete(l)
            if mc.objExists('boolCleanShader') == 0:
                shd = mc.shadingNode('surfaceShader', name=('boolCleanShader'), asShader=True)
                shdSG = mc.sets(name=('boolCleanShaderSG'), empty=True, renderable=True, noSurfaceShader=True)
                mc.connectAttr((shd +'.outColor'), (shdSG +'.surfaceShader'))
            mc.setAttr ('boolCleanShader.outColor', 1,0,0, type = 'double3' )
            mc.polySphere(r=0.01, sx=30, sy=30, ch=1, n='boolDispRedDot')
            mc.setAttr("boolDispRedDotShape.overrideEnabled",1)
            mc.setAttr("boolDispRedDotShape.overrideColor",4)
            mc.setAttr("boolDispRedDot.hiddenInOutliner",1)
            mc.sets('boolDispRedDot', e=True, forceElement = 'boolCleanShaderSG')
            newNode = mc.distanceDimension(sp=(1,0,0), ep =(-1,0,0))
            mc.rename(newNode,'boolCamDistance')
            connected_node = mc.listConnections('boolCamDistance', source=True, destination=False)
            mc.connectAttr( 'boolDispRedDot.center', ('boolCamDistance.endPoint'),f=1)
            camName = getCurrentCam()
            mc.connectAttr( camName[0] + '.center', ('boolCamDistance.startPoint'),f=1)
            mc.delete(connected_node)
            mc.rename('boolCamDistanceNode')
            mc.setAttr("boolCamDistanceNode.hiddenInOutliner",1)
            mc.setAttr("boolCamDistanceNode.visibility",0)
            expression = """
            if (boolCamDistance.distance < 2){
                boolDispRedDot.scaleX = boolCamDistance.distance / 4;
                boolDispRedDot.scaleY = boolCamDistance.distance / 4;
                boolDispRedDot.scaleZ = boolCamDistance.distance / 4;
            }
            """
            mc.expression(s=expression, o='boolCamDistance', ae=True, uc='all')
            
            for t in range(len(toDOList)):
                if t == 0:
                    mc.move(toDOList[t][1][0],toDOList[t][1][1],toDOList[t][1][2],'boolDispRedDot', a =True, ws=True)
                else:
                    newInst = mc.instance('boolDispRedDot')
                    mc.move(toDOList[t][1][0],toDOList[t][1][1],toDOList[t][1][2],newInst, a =True, ws=True)
            getAllDot = mc.ls('boolDispRedDot*',fl=1,transforms=1)
            for g in range(1,len(getAllDot)):
                mc.connectAttr( 'boolDispRedDot.scale', (getAllDot[g]+'.scale'),f=1)
            mc.createDisplayLayer(name='BoolRedDotLayer')
            allRDot = mc.ls('boolDispRedDot',fl=1)
            mc.editDisplayLayerMembers('BoolRedDotLayer', allRDot)
            mc.setAttr('BoolRedDotLayer.displayType', 2)

        
def snap2Closest():
    shorest = 10000
    closestVtx = ""
    selectVtx = mc.filterExpand(sm=31)
    if len(selectVtx) == 1:
        mc.GrowPolygonSelectionRegion()
        grow = mc.ls(sl=True, fl=True)
        mc.polySelectConstraint(mode=3, type=0x8000, where=1)
        mc.polySelectConstraint(disable=True)
        mc.ConvertSelectionToVertices()
        mc.select(grow, add=1)
        mc.select(selectVtx, d=1)
        grow = mc.ls(sl=True, fl=True)
        p1 = mc.pointPosition(selectVtx[0], w=True)
                
        for vtx in grow:
            p2 = mc.pointPosition(vtx, w=True)
            dist = math.sqrt(sum([(a - b) ** 2 for a, b in zip(p1, p2)]))
            if dist < shorest:
                closestVtx = vtx
                shorest = dist
                
        vertPos = mc.pointPosition(closestVtx, w=True)
        mc.move(vertPos[0], vertPos[1], vertPos[2], selectVtx[0])
        mc.polyMergeVertex(closestVtx, selectVtx, d=0.0001, am=1, ch=0,)
    elif len(selectVtx) > 1:
        mc.MergeToCenter()
       
def boolCleanTriangle():
    boolCleanSide = mc.checkBox('boolCleanSide',q=1,v=1)
    boolFaces = mc.filterExpand(sm=34)
    if boolFaces:
        mesh = boolFaces[0].split('.')[0]
        if mc.objExists('boolFacesSet'):
            mc.delete('boolFacesSet')
        mc.sets(name="boolFacesSet", text="boolFacesSet")
        if(boolCleanSide == 0):
            mc.ConvertSelectionToEdgePerimeter()
            mc.ConvertSelectionToFaces()
            mc.select(boolFaces,d=1)
        else:
            mc.ConvertSelectionToVertexPerimeter()
            mc.ConvertSelectionToFaces()
            findFaces = mc.ls(sl=1,fl=1)
            otherSideFace = list(set(findFaces)-set(boolFaces))
            getFaces = list(set(findFaces)-set(otherSideFace))
            mc.select(getFaces)
        mc.polySelectConstraint(m=2, sz=3, type = 0x0008)
        mc.polySelectConstraint(disable =True)
        mc.Triangulate()
        mc.delete(mesh,ch=1)
        mc.select('boolFacesSet')
        mc.delete('boolFacesSet')
        mc.button('boolCleanTriangleButton',e=1,en=0)

def boolCleanRestore():
    boolDispRedOff()
    global boolCleanPointData
    meshName = boolCleanPointData.split('.')[0]
    if mc.objExists(meshName):
        dataList = boolCleanPointData.split('@')
        del dataList[-1]
        for r in dataList:
            rawData = r.split(',')
            mc.move(float(rawData[1]), float(rawData[2]), float(rawData[3]),rawData[0] , a =True, ws=True)
    mel.eval('doMenuComponentSelectionExt("' + meshName + '", "facet", 0);')

def cleanBoolNow():
    global sourceListLib
    global targetListLib
    global boolCleanPointData
    global boolBorderCVList
    global boolYellowList
    global boolRedList
    boolYellowList =[]
    boolRedList =[]
    sourceListLib=[]
    targetListLib=[]
    boolFaces = mc.filterExpand(sm=34)
    if boolFaces:
        if mc.objExists('boolFacesSet'):
            mc.delete('boolFacesSet')
        mc.sets(name="boolFacesSet", text="boolFacesSet")
        mc.ConvertSelectionToContainedEdges()
        mc.ConvertSelectionToVertices()
        innerCVList = mc.ls(sl=1,fl=1)
        mc.select(boolFaces)
        mc.ConvertSelectionToVertexPerimeter()
        boolBorderCVList = mc.ls(sl=1,fl=1)
        unwantList = list(set(innerCVList)-set(boolBorderCVList))
        targetList = list(set(innerCVList)-set(unwantList))
        snapSource = list(set(boolBorderCVList)-set(targetList))
        boolYellowList = targetList
        boolRedList = snapSource
        for t in targetList:
            pp = mc.pointPosition(t, w =1)
            data = [t,pp]
            targetListLib.append(data)
        for s in snapSource:
            pp = mc.pointPosition(s, w =1)
            data = [s,pp]
            sourceListLib.append(data)
        mc.button("boolCleanGoButton", e=1,en=0,bgc=[0.24, 0.24, 0.24])
        mc.button("boolCleanUndoButton",e=1,en=1,bgc=[0.4, 0.1, 0])
        mc.button("boolCleanDoneButton", e=1,en=1, bgc=[0.1, 0.4, 0])
        mc.floatSliderGrp("boolCleanerValue", e=1, en=1)
        mc.checkBox('boolCleanSide',e=1,en=1) 
        if boolBorderCVList:
            boolCleanPointData = ''
            for s in boolBorderCVList:
                xA, yA, zA = mc.pointPosition(s, w=1)
                xA = round(xA,4)
                yA = round(yA,4)
                zA = round(zA,4)
                boolCleanPointData = boolCleanPointData + (str(s) + ',' + str(xA) + ',' + str(yA) + ',' + str(zA) + '@')

        boolCleanSide = mc.checkBox('boolCleanSide',q=1,v=1) 
        if(boolCleanSide == 1):
            mc.select(boolYellowList)
        else:
            mc.select(boolRedList)
        boolCleanToogleRdot()

def boolCleanDone():
    global boolBorderCVList
    global sourcelistLib
    global targetListLib
    mc.polyMergeVertex(boolBorderCVList,d=0.001, am=0, ch=1)
    minDistance=  mc.floatSliderGrp("boolCleanerValue", e=1, value=0)
    targetListLib=[]
    sourcelistLib=[]
    mc.button("boolCleanUndoButton",e=1,en=0,bgc=[0.24, 0.24, 0.24])
    mc.button("boolCleanGoButton", e=1,en=1,bgc=[0.4, 0.4, 0.4])
    mc.button("boolCleanDoneButton", e=1,en=0, bgc=[0.24, 0.24, 0.24])
    mc.floatSliderGrp("boolCleanerValue", e=1, en=0)
    mc.checkBox('boolCleanSide',e=1,en=0) 
    mc.select('boolFacesSet')
    if mc.objExists('boolFacesSet'):
        mc.delete('boolFacesSet')
    mc.button('boolCleanTriangleButton',e=1, en=1)
    boolDispRedOff()
    
def boolCleanRev():
    boolCleanRestore()
    cleanBoolNow()
    boolDispRedOff()
    boolCleanToogleRdot()
    minDistance=  mc.floatSliderGrp("boolCleanerValue", e=1, value=0)

def boolCleanUndo():
    global sourcelistLib
    global targetListLib
    minDistance=  mc.floatSliderGrp("boolCleanerValue", e=1, value=0)
    boolCleanRestore()
    mc.select('boolFacesSet')
    mc.button("boolCleanUndoButton",e=1,en=0,bgc=[0.24, 0.24, 0.24])
    mc.button("boolCleanGoButton", e=1,en=1,bgc=[0.4, 0.4, 0.4])
    mc.button("boolCleanDoneButton", e=1,en=0, bgc=[0.24, 0.24, 0.24])
    mc.floatSliderGrp("boolCleanerValue", e=1, en=0)
    mc.checkBox('boolCleanSide',e=1,en=0) 
    targetListLib=[]
    sourcelistLib=[]
    if mc.objExists('boolFacesSet'):
        mc.delete('boolFacesSet')
        
        
def cleanBoolUpdate():
    global sourcelistLib
    global targetListLib
    minDistance=  mc.floatSliderGrp("boolCleanerValue", q=1, value=1)
    boolCleanSide = mc.checkBox('boolCleanSide',q=1,v=1) 
    if(boolCleanSide == 1):
        for t in targetListLib:
            smallestDist = minDistance
            bingo = 0
            storeFound = (0,0,0)
            for s in sourceListLib:
                distance2P = (math.sqrt( ((s[1][0] - t[1][0])**2)  + ((s[1][1] - t[1][1])**2)  + ((s[1][2] - t[1][2])**2) ))
                if distance2P < minDistance:
                    if distance2P < smallestDist:
                        smallestDist = distance2P
                        storeFound = s[1]
                        bingo = bingo + 1
            if bingo == 0:
                pF = t[1]
            else:
                pF = storeFound
            mc.move(pF[0],pF[1],pF[2],t[0] ,ws=1)      
    else:    
        for s in sourceListLib:
            smallestDist = minDistance
            bingo = 0
            storeFound = (0,0,0)
            for t in targetListLib:
                distance2P = (math.sqrt( ((s[1][0] - t[1][0])**2)  + ((s[1][1] - t[1][1])**2)  + ((s[1][2] - t[1][2])**2) ))
                if distance2P < minDistance:
                    if distance2P < smallestDist:
                        smallestDist = distance2P
                        storeFound = t[1]
                        bingo = bingo + 1
            if bingo == 0:
                pF = s[1]
            else:
                pF = storeFound
            mc.move(pF[0],pF[1],pF[2],s[0] ,ws=1)  
    mc.refresh(f=True)

def boolPrecisionSliderUpdate():
    boolPrecisionPlace = 0
    getState = mc.intScrollBar("boolPrecisionScroller", query=1, value= 1)
    if getState == -3:
        mc.floatField("boolFloatPrecision", edit=True, value=0.001, precision=3)
        boolPrecisionPlace = 5
    elif getState == -2:
        mc.floatField("boolFloatPrecision",edit=True, value=0.01, precision=2)
        boolPrecisionPlace = 4
    elif getState == -1:
        mc.floatField("boolFloatPrecision",edit=True, value=0.1, precision=1)
        boolPrecisionPlace = 3
    elif getState == 0:
        mc.floatField("boolFloatPrecision",edit=True, value=1.0, precision=0)
        boolPrecisionPlace = 2
    elif getState == 1:
        mc.floatField("boolFloatPrecision",edit=True, value=10, precision=0)
        boolPrecisionPlace = 1
    elif getState == 2:
        mc.floatField("boolFloatPrecision",edit=True, value=100, precision=0)
        boolPrecisionPlace = 0
    elif getState == 3:
        mc.floatField("boolFloatPrecision",edit=True, value=1000, precision=0)
        boolPrecisionPlace = 0
    boolPrecisionValue = mc.floatField("boolFloatPrecision", query=True, value=1)
    boolMax = boolPrecisionValue
    boolSstep = boolPrecisionValue / 10000.0
    boolFstep = boolPrecisionValue / 1000.0
    mc.floatSliderGrp("boolCleanerValue",edit=True, precision=boolPrecisionPlace, 
                        value=0, sliderStep=boolSstep, fieldStep=boolFstep, 
                        maxValue=boolMax)
def boolCleaner():
    if mc.window("boolCleaner", exists=True):
        mc.deleteUI("boolCleaner", window=True)
    if mc.objExists('boolFacesSet'):
        mc.delete('boolFacesSet')
    mc.window("boolCleaner", title="boolCleaner v1.0", rtf=True, w=380, h=160)
    mc.columnLayout(adj=True)
    mc.text(label="")
    mc.floatSliderGrp("boolCleanerValue", cw1 = 60, cw3=(60, 70, 100), en=0, precision=3, sliderStep=0.00001, fieldStep=0.0001, minValue=0, maxValue=0.1, label="  Threshold", field=True,dc='cleanBoolUpdate()')
    mc.text(label="")
    mc.rowLayout(nc=11, cw =[(1,60), (2,70), (3,90), (4,5), (5,40), (6,20),(7,2), (8,20), (9,2), (10,10), (11,10)])
    mc.text(label="   Precision ")
    mc.floatField("boolFloatPrecision", width=70, precision=1, value=0.1, editable=False)
    mc.intScrollBar("boolPrecisionScroller", width=150, height=18, min=-3, max=3, value=0, step=1, largeStep=10, dc='boolPrecisionSliderUpdate()')
    mc.text(label="")
    mc.checkBox('boolCleanSide',label="Rev",en=0, value= 0,cc='boolCleanRev()') 
    mc.button("boolCleanGoButton", width=25, c="cleanBoolNow()", bgc=[0.4, 0.4, 0.4], label="C")
    mc.text(label="")
    mc.button("boolCleanUndoButton", width=25, c="boolCleanUndo()", bgc=[0.24, 0.24, 0.24],en=0, label="X")
    mc.text(label="")
    mc.button("boolCleanDoneButton", width=25, c="boolCleanDone()", bgc=[0.24, 0.24, 0.24],en=0, label="O")
    mc.text(label="")
    mc.setParent("..")
    mc.separator( height=40, style='in' )
    mc.columnLayout(adj=True)
    mc.rowLayout(nc=10, cw =[(1,10), (2,80), (3,5), (4,80), (5,5), (6,20),(7,2), (8,20), (9,2), (10,10)])
    mc.text(label="")
    mc.checkBox('boolCleanShowDot',label="Show Snap",en=1, value= 1,cc='boolCleanToogleRdot()') 
    mc.text(label="")
    mc.floatSliderGrp("boolCleanRDotSize", field=True, cw2=(30, 50), min=1 ,max=2, fmx = 100, precision=1, value=1, cc='boolCleanUpdateRdotSize()',dc='boolCleanUpdateRdotSize()')
    mc.text(label="")
    mc.button('boolCleanTriangleButton',c="boolCleanTriangle()",w=100, bgc=[0.24, 0.24, 0.24],en=0, label="Triangulate")
    mc.text(label="")
    mc.button('snap2ClosestButton',c="snap2Closest()",w=100, bgc=[0.24, 0.24, 0.24],en=1, label="snap 2 Closest")
    mc.showWindow("boolCleaner")
    boolDispRedOff()
boolCleaner()
