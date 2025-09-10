let express = require('express');
let path = require('path');
let multer = require('multer');
let fs = require('fs');
let { exec } = require('child_process');

var app = express.Router();

// Static File Serving
app.use(express.static(path.join(__dirname, '../public')));
app.use(express.static(path.join(__dirname, '../public/uploads')));

// Multer Configuration for File Uploads
const upload = multer({ dest: 'public/uploads/' });

// Routes for Handlers
app.use('/login', require('./Handlers/login.js'));
app.use('/admin', require('./Handlers/admin.js'));
app.use('/staff', require('./Handlers/staff.js'));
const validMimeTypes = ['image/jpeg', 'image/png', 'image/jpg'];

// Route for Number Plate Detection
app.post('/detect-number-plate', upload.single('image'), async (req, res) => {
    if (!req.file) {
        return res.status(400).json({ success: false, message: 'No file uploaded.' });
    }

    const imagePath = path.resolve(req.file.path); // Use absolute path
    const pythonScriptPath = path.resolve(__dirname, 'number_plate_detection.py');

    console.log(`Executing Python script: python ${pythonScriptPath} ${imagePath}`);

    try {
        // Execute Python script
        exec(`python ${pythonScriptPath} "${imagePath}"`, (error, stdout, stderr) => {
            if (error) {
                console.error(`Execution Error: ${error.message}`);
                return res.status(500).json({
                    success: false,
                    message: 'Error executing Python script.',
                    error: error.message,
                });
            }

            if (stderr) {
                console.error(`Python Script Error: ${stderr}`);
                return res.status(500).json({
                    success: false,
                    message: 'Error in Python script.',
                    stderr: stderr,
                });
            }

            const detectedPlate = stdout.trim();
            console.log(`Python Script Output: ${detectedPlate}`);

            // Delete the uploaded image after processing
            fs.unlink(imagePath, (unlinkError) => {
                if (unlinkError) console.error(`Failed to delete ${imagePath}: ${unlinkError}`);
            });

            if (detectedPlate && detectedPlate !== "No plate detected") {
                return res.json({ success: true, numberPlate: detectedPlate });
            } else {
                return res.json({
                    success: false,
                    message: 'No valid number plate detected.',
                });
            }
        });
    } catch (err) {
        console.error('Error processing the image:', err);
        return res.status(500).json({
            success: false,
            message: 'Server Error: Unable to process the image.',
            error: err.message,
        });
    }
});

module.exports = app;
