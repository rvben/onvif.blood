"""Exchange a SOAP body with an independent XML implementation."""
import subprocess
import sys
import xml.etree.ElementTree as ET


def run(body):
    return subprocess.run([sys.argv[1]], input=body, stdout=subprocess.PIPE,
                          timeout=5, check=True).stdout.decode()


soap = '{http://www.w3.org/2003/05/soap-envelope}'
media = '{http://www.onvif.org/ver10/media/wsdl}'
schema = '{http://www.onvif.org/ver10/schema}'
root = ET.fromstring(bytes.fromhex(run(b'')))
assert root.tag == soap + 'Envelope'
call = root.find(f'{soap}Body/{media}GetStreamUri')
assert call is not None
assert call.findtext(media + 'ProfileToken') == 'porch & yard'
assert call.findtext(f'{media}StreamSetup/{schema}Transport/{schema}Protocol') == 'RTSP'

envelope = ET.Element(soap + 'Envelope')
body = ET.SubElement(envelope, soap + 'Body')
answer = ET.SubElement(body, media + 'GetStreamUriResponse')
value = ET.SubElement(answer, media + 'MediaUri')
uri = 'rtsp://192.0.2.10/live?profile=1&audio=1'
ET.SubElement(value, schema + 'Uri').text = uri
assert run(ET.tostring(envelope)) == uri
print('GetStreamUri request and response matched')
