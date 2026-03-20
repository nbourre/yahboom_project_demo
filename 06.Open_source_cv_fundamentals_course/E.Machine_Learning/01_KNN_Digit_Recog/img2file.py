# encoding=utf-8

from PIL import Image

import numpy as np


def img2txt(img_path, txt_name):
    """
    Convert image data to a txt file.
    :param img_path: image file path
    :type txt_name: output txt file path
    """
    im = Image.open(img_path).convert('1').resize((32, 32))  # type:Image.Image

    data = np.asarray(im)

    np.savetxt(txt_name, data, fmt='%d', delimiter='')

