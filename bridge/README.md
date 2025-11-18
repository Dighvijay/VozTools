# 🔗 Python Bridge - ML Integration

Bridge between AAX plugin and Python ML pipeline.

---

## 📋 Overview

This directory contains Python scripts that allow the C++ AAX plugin to call the existing DubTrim VAD pipeline.

**Two integration approaches:**

1. **`audio_bridge.py`** - File-based bridge (simple, slower)
2. **`ml_inference.py`** - Direct inference API (complex, faster)

---

## 🚀 Quick Test

### Test Audio Bridge

```bash
cd /Users/dighvijaygiri/Projects/side-projects/vad/protools_aax_poc/bridge

# Process a test file
python audio_bridge.py \
  ../dubtrim_poc/data/input/test.wav \
  output.wav \
  --mode mute \
  --fade 50
```

### Test ML Inference

```bash
python ml_inference.py
```

Should output:
```
Testing ML Inference Engine...
VAD model loaded on cpu
Detected X speech segments
Processed: 48000 -> 48000 samples
✓ ML Inference Engine working
```

---

## 📖 Usage

### From Command Line

```bash
python audio_bridge.py INPUT.wav OUTPUT.wav [OPTIONS]

Options:
  --mode {trim,mute}     Processing mode (default: trim)
  --fade MS              Fade duration in ms (default: 50)
  --threshold FLOAT      Speech threshold 0-1 (default: 0.3)
  --device {cpu,cuda}    Device to run on (default: cpu)
```

### From C++ Plugin

```cpp
// In DubTrimTest_Processor.cpp

void ProcessAudio(const float** in, float** out, int numSamples)
{
    // Write input to temp file
    std::string tempIn = "/tmp/dubtrim_input.wav";
    WriteWAV(tempIn, in[0], numSamples, sampleRate);
    
    // Call Python bridge
    std::string cmd = "python3 bridge/audio_bridge.py " +
                      tempIn + " /tmp/dubtrim_output.wav " +
                      "--mode mute --fade 50";
    int result = system(cmd.c_str());
    
    if (result == 0) {
        // Read processed audio
        ReadWAV("/tmp/dubtrim_output.wav", out[0]);
    }
}
```

---

## 🔧 Integration Methods

### Method 1: File-Based (Current)

**Pros:**
- Simple to implement
- Easy to debug
- Reuses existing code

**Cons:**
- File I/O overhead (~50-100ms)
- Disk space needed
- Process spawn latency

**Best for:**
- Initial testing
- Proof of concept
- Offline processing

### Method 2: Named Pipes (Future)

```python
# Server side (Python)
import os
os.mkfifo('/tmp/dubtrim_pipe')

while True:
    with open('/tmp/dubtrim_pipe', 'rb') as pipe:
        audio_data = pipe.read()
        processed = process_audio(audio_data)
        pipe.write(processed)
```

```cpp
// Client side (C++)
int pipe = open("/tmp/dubtrim_pipe", O_RDWR);
write(pipe, audioData, size);
read(pipe, processedData, size);
```

**Pros:**
- No file I/O
- Lower latency
- Persistent connection

**Cons:**
- More complex
- Platform-specific
- Error handling

### Method 3: Shared Memory (Advanced)

```python
from multiprocessing import shared_memory

shm = shared_memory.SharedMemory(name='dubtrim_buffer', create=True, size=1024*1024)
```

```cpp
#include <sys/mman.h>

int fd = shm_open("dubtrim_buffer", O_RDWR, 0666);
void* ptr = mmap(0, size, PROT_READ | PROT_WRITE, MAP_SHARED, fd, 0);
```

**Pros:**
- Zero-copy
- Lowest latency
- High performance

**Cons:**
- Complex implementation
- Synchronization needed
- Platform-specific

---

## 🎯 Performance Comparison

| Method | Latency | Throughput | Complexity |
|--------|---------|------------|------------|
| **File I/O** | ~100ms | 5× RT | Low |
| **Named Pipes** | ~20ms | 10× RT | Medium |
| **Shared Memory** | ~5ms | 20× RT | High |
| **ONNX (C++)** | ~2ms | 50× RT | Medium |

**Recommendation:** Start with file I/O, migrate to ONNX for production.

---

## 🧪 Testing

### Unit Tests

```bash
pytest test_bridge.py
```

### Integration Tests

```bash
# Test with various audio files
for file in ../dubtrim_poc/data/input/*.wav; do
    python audio_bridge.py "$file" "output/$(basename $file)" --mode trim
done
```

### Performance Tests

```bash
# Measure processing time
time python audio_bridge.py large_file.wav output.wav
```

---

## 🐛 Troubleshooting

### "Module not found"

```bash
# Ensure dubtrim_poc is accessible
export PYTHONPATH="/Users/dighvijaygiri/Projects/side-projects/vad:$PYTHONPATH"
```

### "No speech detected"

```bash
# Lower threshold
python audio_bridge.py input.wav output.wav --threshold 0.2
```

### "Permission denied"

```bash
# Check temp directory permissions
ls -la /tmp/
chmod 777 /tmp/dubtrim_*
```

---

## 📊 Example Output

```
Processing: test_audio.wav
Mode: mute, Fade: 50ms, Threshold: 0.3
Loaded: 480000 samples at 48000 Hz
VAD model loaded successfully on cpu
Detected 12 speech segments
Merged to 8 segments
Saved: output.wav

==================================================
Processing Complete
==================================================
Segments detected: 8
Input duration: 10.00s
Output duration: 10.00s
Mode: mute
==================================================
```

---

## 🔮 Future Enhancements

### Phase 2: Persistent Python Process

Keep Python running to avoid spawn overhead:

```cpp
class PythonBridge {
    FILE* mPythonProcess;
    
    void Initialize() {
        mPythonProcess = popen("python3 ml_server.py", "w");
    }
    
    void Process(const float* audio, int samples) {
        // Send audio to persistent process
        fwrite(audio, sizeof(float), samples, mPythonProcess);
        fflush(mPythonProcess);
    }
};
```

### Phase 3: gRPC Service

```python
# ml_service.py
import grpc
from concurrent import futures

class MLService(ml_pb2_grpc.MLServiceServicer):
    def ProcessAudio(self, request, context):
        audio = np.frombuffer(request.audio_data, dtype=np.float32)
        processed = self.process(audio)
        return ml_pb2.AudioResponse(audio_data=processed.tobytes())
```

```cpp
// C++ client
auto channel = grpc::CreateChannel("localhost:50051", grpc::InsecureChannelCredentials());
auto stub = MLService::NewStub(channel);
auto response = stub->ProcessAudio(request);
```

---

## 📚 Dependencies

```bash
# Install Python dependencies
pip install -r ../dubtrim_poc/requirements.txt

# Additional for bridge
pip install grpcio grpcio-tools  # For gRPC (future)
```

---

## 🎓 Learn More

- `../docs/ARCHITECTURE.md` - System design
- `../docs/NEXT_STEPS.md` - Integration roadmap
- `../dubtrim_poc/README.md` - ML pipeline docs

---

**Python Bridge** - Connecting AAX to ML
