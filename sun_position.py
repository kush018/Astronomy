from math import pi, sin, sqrt, cos
import numpy as np

"""
Program to find the x-y-z coordinates of a planet
Coordinate system:
XY -> reference plane
X -> 0 degree longitude
Longitude is measured along the XY plane, increasing in the anticlockwise direction

Required information:
Semi-major axis (a)
Eccentricity (e)
Inclination of orbital plane with respect to the reference plane (i)
Longitude of ascending node (lan)
Argument of perihelion (omega)
Mean anomaly (M) at the given time (between 0 and 360 degrees)

All angles will be given in degrees
All time will be given in days

Result:
x, y, z coordinates of the given planet with respect to the central body
"""


def XrotMatrix(theta):
    # here theta must be in DEGREES
    theta = theta * pi / 180
    c = cos(theta)
    s = sin(theta)
    return np.array([ [1, 0, 0],
                     [0, c, -s],
                     [0, s, c] ])

def YrotMatrix(theta):
    # here theta must be in DEGREES
    theta = theta * pi / 180
    c = cos(theta)
    s = sin(theta)
    return np.array([ [c, 0, s],
                     [0, 1, 0],
                     [-s, 0, c] ])    

def ZrotMatrix(theta):
    # here theta must be in DEGREES
    theta = theta * pi / 180
    c = cos(theta)
    s = sin(theta)
    return np.array([ [c, -s, 0],
                     [s, c, 0],
                     [0, 0, 1] ])    

class Planet:
    def __init__(self):
        self.a = 1
        self.e = 0
        self.i = 0
        self.lan = 0
        self.omega = 0
        

    def predict(self, meanAnomaly):
        # meanAnomaly is in degrees

        M = meanAnomaly * 2 * pi / 180
        # M is in RADIANS and in between 0 and 2pi
        # Use the formula M = E - esinE where E is in RADIANS and between 0 and 2pi
        # M is an increasing function in terms of E because 0 < e < 1
        lowerE = 0
        upperE = 2 * pi
        for i in range(20):
            middleE = (lowerE + upperE) / 2
            middleM = middleE - self.e * sin(middleE)
            if (middleM >= M):
                upperE = middleE
            else:
                lowerE = middleE
        E = (upperE + lowerE) / 2 # in radians
        # E is in radians, and represents the eccentric anomaly of the planet
        e = self.e
        a = self.a # axes of the ellipse
        b = a * sqrt(1 - e**2)
        pos = np.array([a*cos(E) - a*e, b*sin(E), 0])
        pos = pos.reshape((3,1))
        pos = ZrotMatrix(self.lan) @ XrotMatrix(self.i) @ ZrotMatrix(self.omega) @ pos

        return pos

def equatorialToHorizontal(equatorialPos, latitude, siderealTime):
    """
    Here, equatorialPos is an XYZ vector
    Returns horizontalPos which is an XYZ vector but taken from the horizontal coordinate system

    latitude -> in degrees, +ve for north side, -ve for south side
    siderealTime -> local sidereal time in hours, between 0 and 24
    equatorialPos -> numpy array of size 3

    returns: horizontalPos

    details of horizontalPos coordinate system
    Z -> zenith
    X -> points to south pole
    """

    # note that 1 hour = 15 degrees
    return YrotMatrix(latitude - 90.0) @ ZrotMatrix(-15.0 * siderealTime) @ equatorialPos

class Sunrise:
    """
    Longitude -> positive in E direction (measured in degrees)
    Latitude -> positive in N direction (measured in degrees)
    localSiderealTime -> measured in hours
    """
    def __init__(self):
        self.latitude = 0
        self.longitude = 0
        self.days = 0
        self.hours = 0.0

        self.localSiderealTime = 0.0

    def setParameters(self, datetime, UTCOffset):
        """
        datetime: in format "dd/mm/yyyy hh:mm:ss"
                             
        UTCOffset: float (in hours) must be a signed value

        function:
        sets the value of self.hours and self.days based on time from the EPOCH January 1st, 2000 UT (midnight)
        """

        dd = int(datetime[0:2])
        mm = int(datetime[3:5])
        yyyy = int(datetime[6:10])
    
        hours = int(datetime[11:13])
        mins = int(datetime[14:16])
        secs = int(datetime[17:19])

        assert yyyy >= 2000, "Year >= 2000"

        self.days = (yyyy - 2000) * 365  # normal years
        leapYears = (yyyy - 2000 - 1) // 4 - (yyyy - 2000 - 1) // 100 + (yyyy - 2000 - 1) // 400 + 1
        self.days += leapYears
        
        isLeapYear = False
        if yyyy % 4 == 0:
            isLeapYear = True
        if yyyy % 100 == 0:
            isLeapYear = False
        if yyyy % 400 == 0:
            isLeapYear = True

        daysSinceMonth = [0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334, 365]
        #                    Jan Feb Mar ...

        self.days += daysSinceMonth[mm-1]
        if mm > 2 and isLeapYear:
            # Jan and Feb are guaranteed to be over
            self.days += 1

        self.days += dd - 1

        self.hours += hours
        self.hours += mins / 60.0
        self.hours += secs / 3600.0

        self.hours -= UTCOffset

        GSTatEpoch = 6.6642829487
        LSTatEpoch = GSTatEpoch + self.longitude/15.0
        self.localSiderealTime = LSTatEpoch + 0.0657098244 * self.days + 1.00273791 * self.hours
        self.localSiderealTime = self.localSiderealTime % 24.0

        

        
        
        
        
        
        
        
        









        


    