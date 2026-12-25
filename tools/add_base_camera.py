"""Add cameras to the QRB robot base mini MJCF.

Usage:
  python3 -I tools/add_base_camera.py <qrb_amr_nav_sim/description/qrb_robot_base_mini.xml> <out.xml>
  python3 -I tools/add_base_camera.py --followme-camera <qrb_amr_nav_sim/description/qrb_robot_base_mini.xml> <out.xml>

The base camera is from qrb_ros_sim_gazebo config/params/rgb_camera_params.yaml: 1280x720 and a horizontal FOV of
1.640609 rad, so a vertical FOV of 2 * atan(tan(1.640609 / 2) * 720 / 1280) = 62.1974 deg, on base_camera_link.
MuJoCo cameras look along local -Z with +Y up and ROS links are +X forward, +Z up; the optical-frame site is
ROS's +Z forward, +Y down. user="1" makes it RGB only; Qualcomm's sample runs with the depth camera off.

The optional --followme-camera flag also inserts the Follow-Me RGB-D camera used by the Follow-Me Objective.
"""

import argparse
import sys
import xml.etree.ElementTree as ET

MOUNT_BODY = "base_camera_link"

# Optical-frame orientation shared by both cameras (ROS +Z forward, +Y down).
OPTICAL_XYAXES = "0 -1 0 0 0 -1"
CAMERA_XYAXES = "0 -1 0 0 0 1"

BASE_CAMERA = {
    "camera": dict(
        name="camera", mode="fixed", resolution="1280 720", fovy="62.1974",
        user="1", xyaxes=CAMERA_XYAXES,
    ),
    "site": dict(name="camera_optical_frame", xyaxes=OPTICAL_XYAXES, group="4"),
}

FOLLOWME_CAMERA = {
    "camera": dict(
        name="followme_camera", mode="fixed", resolution="1280 720", fovy="62.1974",
        xyaxes=CAMERA_XYAXES,
    ),
    "site": dict(name="followme_camera_optical_frame", xyaxes=OPTICAL_XYAXES, group="4"),
}


def insert_camera(mount, spec):
    """Insert <camera> and its optical-frame <site> before the first child <body>, idempotently."""
    name = spec["camera"]["name"]
    if mount.find(f"camera[@name='{name}']") is not None:
        return
    camera = ET.Element("camera", spec["camera"])
    site = ET.Element("site", spec["site"])
    child_body = mount.find("body")
    index = list(mount).index(child_body) if child_body is not None else len(mount)
    mount.insert(index, site)
    mount.insert(index, camera)


def main(src, dst, followme_camera=False):
    tree = ET.parse(src)
    mount = tree.getroot().find(f".//body[@name='{MOUNT_BODY}']")
    if mount is None:
        sys.exit(f"error: body '{MOUNT_BODY}' not found in {src}")

    insert_camera(mount, BASE_CAMERA)
    if followme_camera:
        insert_camera(mount, FOLLOWME_CAMERA)

    ET.indent(tree)
    tree.write(dst, encoding="utf-8", xml_declaration=False)
    with open(dst, "a", encoding="utf-8") as f:
        f.write("\n")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--followme-camera",
        action="store_true",
        help="also add the Follow-Me RGB-D camera",
    )
    parser.add_argument("src", help="input QRB robot base mini MJCF")
    parser.add_argument("dst", help="output MJCF")
    args = parser.parse_args()
    main(args.src, args.dst, followme_camera=args.followme_camera)
