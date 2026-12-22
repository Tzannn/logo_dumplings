export default {
  multipass: true,
  floatPrecision: 1,
  plugins: [{
    name: 'preset-default',
    params: { overrides: {
      // keep part names, and keep every stroke its own path, so the files stay easy to edit
      cleanupIds: false,
      mergePaths: false,
      // keep the print size in mm; converting only one side to px could distort the logo in some apps
      cleanupNumericValues: { convertToPx: false, floatPrecision: 3 },
      // keep every colour as a full six-digit code, such as #ffffff, never #fff or white: the pack and the preview read them that way
      convertColors: { shorthex: false, shortname: false },
    } },
  }],
};
