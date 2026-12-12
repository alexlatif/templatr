import {defineConfig} from 'vite';

export default defineConfig({
  preview: {
    host: '127.0.0.1',
    port: 4310,
    strictPort: true,
    // The sandboxed App iframe has an opaque origin. Serve only the built assets here.
    cors: {origin: 'null'},
  },
});
