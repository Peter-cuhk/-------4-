def sysCall_init():
    sim = require('sim')
    simVision = require('simVision')
    simIM = require('simIM')

    self.sensorH = sim.getObject('..')
    self.counter = 0
    self.handleEvery = 5

def sysCall_cleanup():
    sim.resetVisionSensor(self.sensorH)

def sysCall_sensing():
    if self.counter % self.handleEvery == 0:
        trigger, packet1, packet2 = sim.handleVisionSensor(self.sensorH)
        if trigger == 1:
            sim.addLog(sim.verbosity_scriptinfos, "Sensor was triggered. Packet 2 contains: {}".format(packet2))
    self.counter += 1

def sysCall_vision(inData):
    simVision.sensorImgToWorkImg(inData['handle'])
    simVision.edgeDetectionOnWorkImg(inData['handle'], 0.2)
    simVision.swapWorkImgWithBuffer1(inData['handle'])
    simVision.uniformImgToWorkImg(inData['handle'], [0.5, 0.25, 0])
    simVision.addBuffer1ToWorkImg(inData['handle'])
    simVision.workImgToSensorImg(inData['handle'])
    
    imgHandle = simIM.readFromVisionSensor(inData['handle'])
    center = [inData['resolution'][0] // 2, inData['resolution'][1] // 2]
    radius = (inData['resolution'][0] + inData['resolution'][1]) // 8
    simIM.circle(imgHandle, center, radius, [255, 255, 0], 4)
    simIM.writeToVisionSensor(imgHandle, inData['handle'])
    simIM.destroy(imgHandle)

    image, res = sim.getVisionSensorImg(inData['handle'])
    sim.transformImage(image, res, 4)
    image = sim.transformBuffer(image, sim.buffer_uint8rgb, 1, 0, sim.buffer_uint8bgr)
    sim.setVisionSensorImg(inData['handle'], image)
    
    outData = {}
    outData['trigger'] = True
    outData['packedPackets'] = [sim.packFloatTable([1, 42, 57])]
    return outData
