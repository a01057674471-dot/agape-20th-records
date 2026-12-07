import { defineConfig } from 'vite';
import { viteSingleFile } from 'vite-plugin-singlefile';

// 한 개의 index.html 로 묶어서 어떤 정적 호스팅에도 그대로 올릴 수 있게 한다.
export default defineConfig({
  base: './',
  plugins: [viteSingleFile()],
  build: { target: 'es2022', chunkSizeWarningLimit: 4000 },
});
