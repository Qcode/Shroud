from __future__ import print_function
import sys, traceback, csv
import xml.etree.ElementTree as ET
import Ice
import time

Ice.loadSlice(["-I.", "AnalyzerRemoteControl.ice", "BluetoothAnalyzerRemoteControl.ice"])
import Ellisys.Platform.NetworkRemoteControl.Analyzer

HOST_IP   = "localhost"
HOST_PORT = 12345
PROXY_STRING = "{0}:tcp -h {1} -p {2}".format(
    Ellisys.Platform.NetworkRemoteControl.Analyzer.AnalyzerRemoteControlIdentity,
    HOST_IP, HOST_PORT
)

def mac_to_long(mac_str):
    return int(mac_str.replace(":", ""), 16)

def export_to_csv(remote_control, output_filename):
    with open(output_filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        header_written = False

        def batched(items, size=50):
            for i in range(0, len(items), size):
                yield items[i:i + size]

        def recurse(handle):
            nonlocal header_written
            child_count = remote_control.GetOverviewItemChildCount(handle)
            if child_count == 0:
                return
            children = remote_control.GetOverviewItemChildren(handle, 0, child_count)
            for batch in batched(children, size=50):
                xml_reports = remote_control.GetOverviewItemsXmlReportFiltered(
                    batch, ["Overview Columns"]
                )
                for child, xml_report in zip(batch, xml_reports):
                    if not xml_report or not xml_report.strip():
                        recurse(child)
                        continue
                    root = ET.fromstring(xml_report)
                    if len(root) == 0:
                        recurse(child)
                        continue
                    columns = root[0]
                    if not header_written:
                        writer.writerow(col.attrib.get('name', '') for col in columns)
                        header_written = True
                    writer.writerow(col.attrib.get('value', '') for col in columns)
                    recurse(child)

        recurse(remote_control.OverviewRootItem())

communicator = None
try:
    communicator = Ice.initialize(["Ice.MessageSizeMax", "65536"])
    communicator.getProperties().setProperty("Ice.Default.EncodingVersion", "1.0")
    proxy = communicator.stringToProxy(PROXY_STRING)
    remote_control = Ellisys.Platform.NetworkRemoteControl.Analyzer.AnalyzerRemoteControlPrx.checkedCast(proxy)
    bt_remote_control = Ellisys.Platform.NetworkRemoteControl.Analyzer.BluetoothAnalyzerRemoteControlPrx.checkedCast(proxy)
    if not remote_control:
        sys.exit("Invalid proxy: {0}".format(PROXY_STRING))
    bt_remote_control.ConfigureDeviceFilter(
        Ellisys.Platform.NetworkRemoteControl.Analyzer.DeviceFilterMode.KeepOnly,
        [mac_to_long(m) for m in sys.argv[2:]]
    )
    time.sleep(1)
    print("Creating CSV output from currently open trace...")
    export_to_csv(remote_control, sys.argv[1])
    remote_control.ReleaseAllOverviewItemHandles()
except Exception:
    traceback.print_exc()
finally:
    if communicator:
        try:
            communicator.destroy()
        except Exception:
            traceback.print_exc()
