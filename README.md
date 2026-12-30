# onvif

Build and parse ONVIF camera messages in Blood.

## Install

```sh
blood pkg add github:rvben/onvif.blood@v0.1.0 --name onvif
```

This workspace uses Blood 0.0.23.

## Usage

Use `probe` and `probe_matches` for WS-Discovery. For a known device, choose a
`Call` and build a SOAP request with `request`. Send it over your own HTTP
transport. Pass the status, optional authentication challenge and response body
to `Answer.read`. Read profiles, stream and snapshot URIs, PTZ presets or event
notifications from the result. The parser limits a response to 1 MiB.

The example parses a GetStreamUri response offline. See [the message
tests](onvif_tests.blood) for discovery, camera clock offsets, PTZ and event
subscriptions. The caller chooses endpoints, validates returned URLs, supplies
time and nonces, and owns transport security. This package depends on Blood’s XML
package. Camera firmware varies. Test against the devices you intend to use.

Run [the example](example/main.blood) with `make example`. Expected output

```text
rtsp://192.0.2.10/live
```

## Checks

`make check` runs type checking, lint, tests and the example. `make outside`
checks the current commit in a separate project. After a release, `make installed`
installs the tagged dependency in an empty package cache and checks its output.

`make interop` uses Python 3’s XML library to check profile, stream and snapshot
requests. It tests profile token escaping, SOAP 1.1 and 1.2 URI responses and
elements with the same local name in different namespaces. It runs offline.

## Try another compiler

From the repository root, run the checks and [example](example/main.blood)
with a specific Blood executable. Use an absolute path to the unpacked compiler.

```sh
make compat BLOOD=/path/to/blood
```

The target prints the compiler version, ignores workspace toolchain pins for this
run and reruns the tests without cached verdicts.
This needs Python 3 and network access. The XML dependency follows the compiler version.
The target updates the lock in a temporary copy and leaves the workspace lock unchanged.

## Related Blood libraries

- [rtsp.blood](https://github.com/rvben/rtsp.blood) Negotiate camera streams and parse RTSP, SDP and RTP packets.
- [mqtt.blood](https://github.com/rvben/mqtt.blood) Publish events and subscribe to commands over MQTT 3.1.1.
- [rtc.blood](https://github.com/rvben/rtc.blood) Send media over WebRTC with an experimental transport.
- [h264.blood](https://github.com/rvben/h264.blood) Decode progressive H.264 video into YCbCr planes in pure Blood.
- [bitstream.blood](https://github.com/rvben/bitstream.blood) Read H.264 and H.265 picture headers for hardware decoding.
- [vision.blood](https://github.com/rvben/vision.blood) Prepare images for detection, measure motion and track objects.
- [onnx.blood](https://github.com/rvben/onnx.blood) Run float32 models with an installed copy of ONNX Runtime.

## License

[MIT](LICENSE).
