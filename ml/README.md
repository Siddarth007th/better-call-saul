# ML Module - Ollama Integration

## Model Information

**Model**: `llama3.1:8b-instruct-q4_K_M`  
**Size**: 4.9 GB  
**Quantization**: Q4_K_M (4-bit quantization)  
**Hardware**: M4 MacBook Air (ARM64)  
**Status**: ✓ Installed and Validated

## Benchmark Results

### Performance Metrics
- **Inference Speed**: 24.66 tokens/sec
- **Total Duration**: 31.15 seconds
- **Load Duration**: 23.98 seconds
- **Prompt Eval Rate**: 41.85 tokens/s
- **Eval Count**: 164 tokens
- **Eval Duration**: 6.65 seconds

### Test Query
```
"What is Section 302 of the Indian Penal Code?"
```

### Response Quality
The model correctly answered the query with accurate information about Section 302 of the Indian Penal Code, demonstrating:
- Accurate legal knowledge
- Clear explanation structure
- Contextual understanding
- Proper formatting

## API Verification

### Streaming API Status
✓ **PASSED** - Streaming API fully functional

**Endpoint**: `http://localhost:11434/api/chat`

**Test Command**:
```bash
curl -s http://localhost:11434/api/chat \
  -d '{"model":"llama3.1:8b-instruct-q4_K_M","messages":[{"role":"user","content":"Hi"}],"stream":true}' \
  | head -5
```

**Response Format**: JSON with incremental token streaming

## Model Purpose

This base model (`llama3.1:8b-instruct-q4_K_M`) serves as the foundation for:
- **Task 10**: RAG service integration
- **Task 12**: Streaming endpoint implementation
- **Task 17**: Model import and deployment

### Future Fine-tuning
After Task 11 (fine-tuning), this model will be replaced with a custom `saulgpt` model trained on Indian legal documents.

## Hardware Compatibility

The Q4_K_M quantization was specifically chosen for M4 MacBook Air because:
- Fits within available RAM (~8GB)
- Maintains reasonable inference speed (24.66 tokens/sec)
- Provides good quality/performance tradeoff
- Supports streaming inference

## Installation & Usage

### Pull Model
```bash
ollama pull llama3.1:8b-instruct-q4_K_M
```

### Run Interactively
```bash
ollama run llama3.1:8b-instruct-q4_K_M
```

### API Server
```bash
# Ollama runs on localhost:11434 by default
curl http://localhost:11434/api/chat \
  -d '{"model":"llama3.1:8b-instruct-q4_K_M","messages":[{"role":"user","content":"Your query"}]}'
```

## Evidence Files

- Benchmark results: `.sisyphus/evidence/task-6-ollama-benchmark.txt`
- Streaming test: `.sisyphus/evidence/task-6-streaming.txt`

## Next Steps

1. **Task 8**: Parse BNS/BNSS/BSA documents
2. **Task 9**: Chunk and embed legal documents
3. **Task 10**: Integrate with RAG service
4. **Task 11**: Fine-tune on legal dataset
5. **Task 12**: Deploy streaming endpoint
