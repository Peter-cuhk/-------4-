import math

def sysCall_init():
    sim = require('sim')
    simVision = require('simVision')
    self.imageMap1, self.depthScaling1 = generateCylindricalView()
    self.imageMap2 = generateTwistedView()
    self.t = sim.getSystemTime()
    self.mode = 0

def sysCall_vision(inData):
    dt = sim.getSystemTime() - self.t
    if dt > 2:
        self.mode += 1
        if self.mode > 4:
            self.mode = 0
        if self.mode == 1:
            simVision.distort(inData['handle'], self.imageMap1, self.depthScaling1)
        if self.mode == 4:
            simVision.distort(inData['handle'], self.imageMap2, None)
        self.t = sim.getSystemTime()
    if self.mode in [1, 3, 4]:
        simVision.distort(inData['handle'])
    if self.mode in [2, 3]:
        simVision.sensorDepthMapToWorkImg(inData['handle'])
        simVision.intensityScaleOnWorkImg(inData['handle'], 0, 1, False)
        simVision.workImgToSensorImg(inData['handle'])

def generateCylindricalView():
    xAngle = 90 * (math.pi / 180)
    yAngle = 90 * (math.pi / 180)
    res = [512, 512]
    halfAngleX = xAngle / 2
    halfAngleY = yAngle / 2
    dx = xAngle / (res[0] - 1) if res[0] > 1 else 0
    dy = yAngle / (res[1] - 1) if res[1] > 1 else 0
    map = []
    depthS = []
    for j in range(res[1]):
        for i in range(res[0]):
            angleX = -halfAngleX + i * dx
            angleY = -halfAngleY + j * dy
            
            x = math.cos(angleX) * math.cos(angleY)
            y = math.sin(angleX) * math.cos(angleY)
            z = math.sin(angleY)
            
            maxV = max(abs(x), abs(y), abs(z))
            x, y, z = x / maxV, y / maxV, z / maxV
            xl, yl = y, z
            
            pixelX = math.floor(abs((xl + 1) * 0.5 * res[0] - 0.1))
            pixelY = math.floor(abs((yl + 1) * 0.5 * res[1] - 0.1))
            map.append(pixelX + pixelY * res[0])
            depthS.append(abs(1 / (math.cos(math.atan(xl)) * math.cos(math.atan(yl)))))
    return map, depthS

def generateTwistedView():
    res = [512, 512]
    ang = 2
    map = list(range(res[0] * res[1]))
    for y in range(-res[1] // 2, res[1] // 2):
        for x in range(-res[0] // 2, res[0] // 2):
            a = math.atan2(y, x)
            r = math.sqrt(x**2 + y**2)
            if r < 0.49 * res[0]:
                a += 2 * r * ang / res[0]
                nx, ny = math.floor(r * math.cos(a)), math.floor(r * math.sin(a))
                p = nx + res[0] // 2 + (ny + res[1] // 2) * res[0]
                map[x + res[0] // 2 + (y + res[1] // 2) * res[0]] = p
    return map
