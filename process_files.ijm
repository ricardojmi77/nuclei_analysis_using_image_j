setBatchMode(true); 
inputDir = "C:/Users/ASUS TUF/OneDrive - yachaytech.edu.ec/Documents/Yachay_Tech/YT-Semester_10/YT_S10-Bio_Imaging/YT_S10_BI-Docs/BI-Cell_Counting/data/selected_images/";
outputDir = inputDir + "results/";

if (!File.exists(outputDir)) {
    File.makeDirectory(outputDir);
}

list = getFileList(inputDir);
for (k=0; k<list.length; k++) {
    if (endsWith(list[k], ".tif")) {
        path = inputDir + list[k];
        open(path);
        
        // Operaciones
        run("Make Binary", "calculate");
        run("Fill Holes");
        run("Watershed");
        run("Set Measurements...", "area shape display redirect=None decimal=3");
        
        // Analyze Particles con 'clear' elimina la necesidad de cerrar la ventana antes
        run("Analyze Particles...", "size=50-Infinity circularity=0.35-1.00 display clear add");
        
        // Guardar usando el nombre original para evitar confusiones
        saveAs("Results", outputDir + "result_" + list[k] + ".csv");
        
        close(); // Cierra la imagen
    }
}
setBatchMode(false);
print("Proceso terminado");