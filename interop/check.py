"""Exchange media requests and responses with an independent XML implementation."""
import subprocess
import sys
import xml.etree.ElementTree as ET


def run(op, body=b""):
    return subprocess.run([sys.argv[1]], input=op + body, stdout=subprocess.PIPE,
                          timeout=5, check=True).stdout.decode()


soap = "{http://www.w3.org/2003/05/soap-envelope}"
media = "{http://www.onvif.org/ver10/media/wsdl}"
schema = "{http://www.onvif.org/ver10/schema}"


def request(op, name):
    root = ET.fromstring(run(op))
    call = root.find(f"{soap}Body/{media}{name}")
    if root.tag != soap + "Envelope" or call is None:
        raise ValueError(f"missing {name} in SOAP envelope")
    return call


def response(ns, element):
    envelope = ET.Element(ns + "Envelope")
    ET.SubElement(envelope, ns + "Body").append(element)
    return ET.tostring(envelope, encoding="utf-8", xml_declaration=True)


request(b"P", "GetProfiles")
profiles = ET.Element(media + "GetProfilesResponse")
tokens = ["porch & yard", 'café "west"']
for token in tokens:
    profile = ET.SubElement(profiles, media + "Profiles", token=token)
    ET.SubElement(profile, schema + "Name").text = "Outdoor"
if run(b"P", response(soap, profiles)).splitlines() != tokens:
    raise ValueError("profile tokens changed or arrived out of order")

for op, name, uri in [
    (b"S", "GetStreamUri", "rtsp://192.0.2.10/live?profile=1&audio=1"),
    (b"J", "GetSnapshotUri", "https://camera.example/image?channel=1&subtype=0"),
]:
    call = request(op, name)
    if call.findtext(media + "ProfileToken") != tokens[0]:
        raise ValueError(f"{name} changed the profile token")
    setup = call.find(media + "StreamSetup")
    if op == b"S":
        if setup is None or setup.findtext(schema + "Stream") != "RTP-Unicast" or (
            setup.findtext(f"{schema}Transport/{schema}Protocol") != "RTSP"
        ):
            raise ValueError("expected unicast RTSP")
    elif setup is not None:
        raise ValueError("unexpected stream setup for a snapshot")
    answer = ET.Element(media + name + "Response")
    value = ET.SubElement(answer, media + "MediaUri")
    ET.SubElement(value, "{urn:other}Uri").text = "rtsp://camera.example/wrong"
    ET.SubElement(value, schema + "Uri").text = f"\n  {uri}\n"
    for ns in [soap, "{http://schemas.xmlsoap.org/soap/envelope/}"]:
        if run(op, response(ns, answer)) != uri:
            raise ValueError(f"{name} URI or namespace mismatch")
print("Profiles, stream and snapshot requests matched, including SOAP 1.1 and 1.2 URI responses")
