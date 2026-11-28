const multer = require("multer");
const storage = multer.diskStorage({
  destination: function (req, file, cb) {
    // console.log({MIMETYPE: file})
    if (file.mimetype.includes("image")) {
      cb(null, "./public/upload/Images");
    }
    if (file.mimetype.includes("video")) {
      cb(null, "./public/upload/Videos");
    }
    if (file.mimetype.includes("audio")) {
      cb(null, "./public/upload/Audios");
    }
  },
  filename: function (req, file, cb) {
    let file_name = null;
    // console.log({MIMETYPE: file.mimetype})
    if (file.mimetype.includes("image")) {
      file_name = "IMAGE-" + Date.now() + ".jpg";
    }

    if (file.mimetype.includes("video")) {
      file_name = "VID-" + Date.now() + ".mp4";
    }
    if (file.mimetype.includes("audio")) {
      file_name = "AUD-" + Date.now() + ".mp3";
    }
    cb(null, file_name);
  },
});
const upload = multer({ storage: storage });

module.exports = upload;
