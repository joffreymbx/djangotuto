const { Sequelize } = require("sequelize");
const sequelize = new Sequelize("digital_isp", "root", "", {
  host: process.env.HOST,
  dialect: "mysql",
  pool: {
    max: 5,
    min: 0,
    acquire: 30000,
    idle: 10000,
  },
});

sequelize
  .authenticate()
  .then(() => {
    console.log("Connecté à la base de données");
  })
  .catch((err) => {
    console.error("Erreur de connexion à la base de données:", err);
  });

module.exports = sequelize;