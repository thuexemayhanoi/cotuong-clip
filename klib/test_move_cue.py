import unittest
from PIL import Image, ImageDraw, ImageFont
from .move_cue import BOX, WAITING, draw_move_cue, landing_frame, move_landed

def font(size):
    return ImageFont.load_default(size=size)

class MoveCueTests(unittest.TestCase):
    def setUp(self):
        self.im=Image.new("RGB",(1080,1920),"black")
        self.draw=ImageDraw.Draw(self.im)

    def cue(self,landed,event="CHIẾU TƯỚNG",move="Pháo 2 tiến 7"):
        return draw_move_cue(self.draw,landed,event,move,font)

    def test_master_landing_frame(self):
        s={"move":"b2b9","from_frame":90,"hit_frame":111}
        self.assertEqual(landing_frame(s,16),111)
        self.assertFalse(move_landed(s,110,16))
        self.assertTrue(move_landed(s,111,16))
        self.assertTrue(move_landed({"move":"b2b9","from_frame":90},106,16))
        self.assertTrue(move_landed({"move":None},90,16))

    def test_no_disclosure_before_landing(self):
        self.assertEqual(self.cue(False),WAITING)
        before=self.im.tobytes()
        self.assertEqual(self.cue(False,"CHIẾU BÍ","Xe 8 bình 9"),WAITING)
        self.assertEqual(self.im.tobytes(),before)

    def test_reveal_after_landing_in_reserved_area(self):
        self.assertEqual(self.cue(True),"CHIẾU TƯỚNG  •  Pháo 2 tiến 7")
        left,top,right,bottom=BOX
        self.assertEqual(self.im.getbbox(),(left,top,right+1,bottom+1))
        after=self.im.tobytes()
        self.cue(False);self.cue(True)
        self.assertEqual(self.im.tobytes(),after)
        self.assertLessEqual(right,1080-180)

if __name__=="__main__":
    unittest.main()
