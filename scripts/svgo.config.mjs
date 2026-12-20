export default {
  multipass: true,
  floatPrecision: 1,
  // keep part names, and keep every stroke its own path, so the files stay easy to edit
  plugins: [{ name: 'preset-default', params: { overrides: { cleanupIds: false, mergePaths: false } } }],
};
