# Créé par eleve, le 08/10/2025 en Python 3.7

#Importation des différents modules pour tkinter
from tkinter import *
from PIL import Image, ImageTk


#Initialisation des variables
tout_les_cases = [] #Ce tableau sera une matrice d'objets de la classe Case. Il représente le damier en arrière-plan
armée_rouge = [] #Ce tableau sera rempli de 6 objets de la classe Personnage représentant les différentes unités de l'armée rouge
armée_bleue = [] #Ce tableau sera rempli de 6 objets de la classe Personnage représentant les différentes unités de l'armée bleue
selection_clic_déplacement = {"unité": None, "case_depart": None} #Ce dictionnaire sert à stocker l'unité et la case de départ de l'unité lors d'un déplacement
selection_clic_attaque = {"attaquant": None, "case_depart": None} #Ce dictionnaire sert à stocker l'attaquant et la case de départ de l'attaquant lors d'un combat
selection_clic_compétence = {"unité": None, "case_depart": None} #Ce dictionnaire sert à stocker l'unité et la case de départ de l'unité lors de l'utilisation d'une compétence


#Fonction pour créer le damier au début de la partie
def interface_damier():
    global armée_rouge, armée_bleue
    x1, y1, x2, y2 = 5, 5, 45, 45
    for i in range(15):
        tout_les_cases.append([])
        for j in range(15):
            tout_les_cases[i].append(Case(j, i, x1, x2, y1, y2))
            tout_les_cases[i][j].CreerCase()
            x1, x2 = x1 + 40, x2 + 40
        x1, x2 = 5, 45
        y1, y2 = y1 + 40, y2 + 40
    for a in armée_rouge:
        a.position(a.pos_x, a.pos_y)
    for a in armée_bleue:
        a.position(a.pos_x, a.pos_y)
    BoutonDam.destroy()
    LabelInfoG.pack()
    BoutonTour.pack()

#Fonction pour redimensionner les images pour qu'elles rentrent dans une case
def redim_img(chemin):
    img = Image.open(chemin).resize((30, 30), Image.LANCZOS)
    return ImageTk.PhotoImage(img)

#Toutes les focntions reliées aux clics des différents boutons de la souris
#Déplacement avec le clic gauche
def clic(event):
    x, y = event.x, event.y
    objets = can.find_overlapping(x, y, x, y)
    for obj_id in objets:
        for i in range(15):
            for j in range(15):
                if tout_les_cases[j][i].personnage and tout_les_cases[j][i].personnage.img_id == obj_id:
                    selection_clic_déplacement["unité"] = tout_les_cases[j][i].personnage
                    selection_clic_déplacement["case_depart"] = tout_les_cases[j][i]
                    tout_les_cases[j][i].personnage.info()
                    return

def bouger(event):
    if selection_clic_déplacement["unité"]:
        x, y = event.x, event.y
        can.coords(selection_clic_déplacement["unité"].img_id, x - 20, y - 20)

def arret(event):
    if selection_clic_déplacement["unité"]:
        x = event.x // 40
        y = event.y // 40
        nouvelle_case = tout_les_cases[y][x]
        if selection_clic_déplacement["unité"].vérif_déplacement(x, y) is True:
            selection_clic_déplacement["unité"].déplacement(nouvelle_case)
            selection_clic_déplacement["case_depart"].personnage = None
        else:
            # Revenir à la case de départ
            selection_clic_déplacement["unité"].position(selection_clic_déplacement["case_depart"].X, selection_clic_déplacement["case_depart"].Y)
        #Réinitialisation
        selection_clic_déplacement["unité"] = None
        selection_clic_déplacement["case_depart"] = None

#Combat avec le clic droit
def attaque(event):
    x = event.x // 40
    y = event.y // 40
    case = tout_les_cases[y][x]
    if selection_clic_attaque["attaquant"] is None:
        if case.est_occupée():
            selection_clic_attaque["attaquant"] = case.personnage
            selection_clic_attaque["case_depart"] = case
    else:
        cible = case.personnage
        if selection_clic_attaque["attaquant"].vérif_combat(cible):
            selection_clic_attaque["attaquant"].combat(cible)
        # Réinitialisation
        selection_clic_attaque["attaquant"] = None
        selection_clic_attaque["case_depart"] = None

#Compétence (pour le Mage et le Prêtre) avec le clic de la molette
def compétence(event):
    x = event.x // 40
    y = event.y // 40
    case = tout_les_cases[y][x]
    if selection_clic_compétence["unité"] is None:
        if case.est_occupée():
            selection_clic_compétence["unité"] = case.personnage
            selection_clic_compétence["case_départ"] = case
            if isinstance(selection_clic_compétence["unité"], Mage):
                if selection_clic_compétence["unité"].vérif_sort():
                    selection_clic_compétence["unité"].sort()
            if isinstance(selection_clic_compétence["unité"], Prêtre) and selection_clic_compétence["unité"].action != 0 and selection_clic_compétence["unité"].comp_ok == 0:
                LabelInfoG.config(text = "Choisir la cible du soin", fg = "black")
    else:
        cible = case.personnage
        if isinstance(selection_clic_compétence["unité"], Prêtre):
            if selection_clic_compétence["unité"].vérif_soin(cible):
                selection_clic_compétence["unité"].soin(cible)
        # Réinitialisation
        selection_clic_compétence["unité"] = None
        selection_clic_compétence["case_depart"] = None


#La classe Jeu qui est la classe mère du programme
class Jeu:
    def __init__(self, t_r, t_b):
        somme = 0
        for i in t_r:
            somme += i
        assert somme == 6, "Votre armée ne comprend pas 6 unités"
        somme = 0
        for i in t_b:
            somme += i
        assert somme == 6, "Votre armée ne comprend pas 6 unités"
        self.t_rouge = t_r
        self.t_bleue = t_b
        self.tour = 0

    #Méthode pour créer le tableau de l'armée rouge en fonction de t_r mis en entrée de la classe.
    #Il renvoie un tableau d'objets des classes filles de la classe Personnage
    def création_rouge(self):
        x = 2
        y = 13
        for i in range(5):
            for j in range (self.t_rouge[i]):
                if i == 0:
                    armée_rouge.append(Héros("HérosRouge#" + str(j), x, y, ImgHérosR))
                elif i == 1:
                    armée_rouge.append(Cavalier("CavalierRouge#" + str(j), x, y, ImgCavalierR))
                elif i == 2:
                    armée_rouge.append(Archer("ArcherRouge#" + str(j), x, y, ImgArcherR))
                elif i == 3:
                    armée_rouge.append(Mage("MageRouge#" + str(j), x, y, ImgMageR))
                elif i == 4:
                    armée_rouge.append(Prêtre("PrêtreRouge#" + str(j), x, y, ImgPrêtreR))
                x += 2
        print(armée_rouge)

    #Idem que pour création_rouge mais avec l'armée bleue cette fois-ci
    def création_bleue(self):
        x = 12
        y = 1
        for i in range(5):
            for j in range (self.t_bleue[i]):
                if i == 0:
                    armée_bleue.append(Héros("HérosBleue#" + str(j), x, y, ImgHérosB))
                elif i == 1:
                    armée_bleue.append(Cavalier("CavalierBleue#" + str(j), x, y, ImgCavalierB))
                elif i == 2:
                    armée_bleue.append(Archer("ArcherBleue#" + str(j), x, y, ImgArcherB))
                elif i == 3:
                    armée_bleue.append(Mage("MageBleue#" + str(j), x, y, ImgMageB))
                elif i == 4:
                    armée_bleue.append(Prêtre("PrêtreBleue#" + str(j), x, y, ImgPrêtreB))
                x -= 2
        print(armée_bleue)

    #Méthode de lancement de la fenêtre et qui crée aussi les deux armées en appelant les méthodes du dessus
    def lancement(self):
        self.création_rouge()
        self.création_bleue()
        fen.mainloop()

    #Méthode pour commencer un nouveau tour des rouges et donc faire en sorte que les bleues ne puissent rien faire pendant ce tour
    def nouveau_tour_rouge(self):
        BoutonTour.config(text = "Finir le tour des rouges", command = self.nouveau_tour_bleue)
        self.vérif_victoire(armée_rouge)
        self.vérif_victoire(armée_bleue)
        for a in range(len(armée_bleue)):
            armée_bleue[a].action = 0
        self.tour += 1
        print(self.tour)
        for i in range(len(armée_rouge)):
            armée_rouge[i].action = 2
            armée_rouge[i].dép_ok = 0
            armée_rouge[i].att_ok = 0
            armée_rouge[i].comp_ok = 0

    #Idem que la méthode nouveau_tour_rouge mais avec les bleues
    def nouveau_tour_bleue(self):
        BoutonTour.config(text = "Finir le tour des bleus", command = self.nouveau_tour_rouge)
        self.vérif_victoire(armée_rouge)
        self.vérif_victoire(armée_bleue)
        for a in range(len(armée_rouge)):
            armée_rouge[a].action = 0
        for i in range(len(armée_bleue)):
            armée_bleue[i].action = 2
            armée_bleue[i].dép_ok = 0
            armée_bleue[i].att_ok = 0
            armée_bleue[i].comp_ok = 0

    #Méthode appelé à chaque tour qui vérifie si une des deux armées à gagner et affiche un message de victoire
    def vérif_victoire(self, armée):
        if armée == armée_rouge:
            if len(armée_bleue) == 0:
                LabelInfoG.config(text = "Victoire de l'armée rouge!!! Bravo valeureux guerriers rouges, vous avez triomphé de votre adversaire! en " + str(self.tour) + " tour!", fg = "black")
        if armée == armée_bleue:
            if len(armée_rouge) == 0:
                LabelInfoG.config(text = "Victoire de l'armée bleue!!! Bravo valeureux guerriers bleus, vous avez triomphé de votre adversaire! en " + str(self.tour) + " tour!", fg = "black")


#La classe qui gère les interactions globales de chaque unité comme l'attaque ou le déplacement
class Personnage:
    #Toutes les différentes stats des personnages seront renseignés ici, chaque type d'unité à des stats différentes, donc elles seront rensignées dans les classes filles
    def __init__(self, n, x, y, img):
        self.pos_x = x
        self.pos_y = y
        self.nom = n
        self.mouvement = mvt
        self.PV = pv
        self.PM = pm
        self.attaque = att
        self.distance_attaque = d_att
        self.action = 0
        self.dép_ok = 0
        self.att_ok = 0
        self.comp_ok = 0
        self.img = img
        self.img_id = None

    #Méthode pour mettre à jour les labels de l'une des deux armées avec les stats d'une unité de cette armée
    def info(self):
        if self in armée_rouge:
            Label_Nom_Rouge.config(text = "Nom de l'unité: " + self.nom)
            Label_PV_Rouge.config(text = "PV: "+ str(self.PV))
            Label_PM_Rouge.config(text = "PM: " + str(self.PM))
            Label_Position_Rouge.config(text = "Position: x: " + str(self.pos_x) + " y: " + str(self.pos_y))
            Label_Distance_mouvement_Rouge.config(text = "Distance mouvement: " + str(self.mouvement))
            Label_Attaque_Rouge.config(text = "Attaque: " + str(self.attaque))
            Label_Distance_attaque_Rouge.config(text = "Distance d'attaque: " + str(self.distance_attaque))
            if isinstance(self, Mage):
                Label_Compétence_Rouge.config(text = "Compétence: Sort, 6 dégâts, 5 PM" )
            elif isinstance(self, Prêtre):
                Label_Compétence_Rouge.config(text = "Compétence: Soin, 8 PV, 5 PM" )
            else:
                Label_Compétence_Rouge.config(text = "Compétence:")
            Label_Action_Rouge.config(text = "Action(s) possible(s) pendant ce tour: " + str(self.action))
            if self.PV <= 0:
                Label_Mort_Rouge.config(text = "MORT!")
            elif self.PV > 0:
                Label_Mort_Rouge.config(text = "")
        elif self in armée_bleue:
            Label_Nom_Bleue.config(text = "Nom de l'unité: " + self.nom)
            Label_PV_Bleue.config(text = "PV: "+ str(self.PV))
            Label_PM_Bleue.config(text = "PM: " + str(self.PM))
            Label_Position_Bleue.config(text = "Position: x: " + str(self.pos_x) + " y: " + str(self.pos_y))
            Label_Distance_mouvement_Bleue.config(text = "Distance mouvement: " + str(self.mouvement))
            Label_Attaque_Bleue.config(text = "Attaque: " + str(self.attaque))
            Label_Distance_attaque_Bleue.config(text = "Distance d'attaque: " + str(self.distance_attaque))
            if isinstance(self, Mage):
                Label_Compétence_Bleue.config(text = "Compétence: Sort, 8 dégâts, 5 PM" )
            elif isinstance(self, Prêtre):
                Label_Compétence_Bleue.config(text = "Compétence: Soin, 10 PV, 5 PM" )
            else:
                Label_Compétence_Bleue.config(text = "Compétence:")
            Label_Action_Bleue.config(text = "Action(s) possible(s) pendant ce tour: " + str(self.action))
            if self.PV <= 0:
                Label_Mort_Bleue.config(text = "MORT!")
            elif self.PV > 0:
                Label_Mort_Bleue.config(text = "")


    #Méthode pour créer ou mettre à jour la position de l'image de l'unité et assigner l'unité à une case
    def position(self, x, y):
        self.pos_x = x
        self.pos_y = y
        tout_les_cases[y][x].personnage = self
        x = x * 40 + 10
        y = y * 40 + 10
        if self.img_id is None:
            self.img_id = can.create_image(x, y, image= self.img, anchor='nw')
        else:
            can.coords(self.img_id, x, y)

    #Méthode de programmation défensive de la méthode déplacement qui vérifie que tout est bon pour la déclencher et envoie un message d'erreur sur la fenêtre sinon
    def vérif_déplacement(self, n_x, n_y):
        if self.dép_ok != 0:
            LabelInfoG.config(text = "Tu ne peux plus te déplacer pendant ce tour!", fg = "red")
            return False
        if self.action <= 0:
            LabelInfoG.config(text = "Ce personnage ne peux plus agir pendant ce tour car il n'a plus de point d'action!", fg = "red")
            return False
        if tout_les_cases[n_y][n_x].est_occupée():
            LabelInfoG.config(text = "Il y'a déjà quelqu'un sur cette case!", fg = "red")
            return False
        dif_x = abs(self.pos_x - n_x)
        dif_y = abs(self.pos_y - n_y)
        if dif_x + dif_y > self.mouvement:
            LabelInfoG.config(text = "Le personnage ne peut pas avancer d'autant de case!", fg = "red")
            return False
        return True

    #Méthode permettant de déplacer une unité
    def déplacement(self, case_cible):
        self.vérif_déplacement(case_cible.X, case_cible.Y)
        self.position(case_cible.X, case_cible.Y)
        LabelInfoG.config(text = self.nom + " s'est déplacé en x: " + str(case_cible.X) + " y: " + str(case_cible.Y), fg = "black")
        self.action -= 1
        self.dép_ok = 1

    #Méthode de programmation défensive de la méthode combat qui vérifie que tout est bon pour la déclencher et envoie un message d'erreur sur la fenêtre sinon
    def vérif_combat(self, cible):
        if cible is None :
            LabelInfoG.config(text = "Il n'y a personne ici!", fg = "red")
            return False
        if self.action <= 0:
            LabelInfoG.config(text = "Ce personnage ne peux plus agir pendant ce tour car il n'a plus de point d'action!", fg = "red")
            return False
        if self.att_ok != 0:
            LabelInfoG.config(text = "Tu ne peux plus attaquer pendant ce tour!", fg = "red")
            return False
        if self in armée_rouge and cible in armée_rouge or self in armée_bleue and cible in armée_bleue:
            LabelInfoG.config(text = "Les deux unités sont dans la même armée, ils ne peuvent pas s'attaquer!", fg = "red")
            return False
        dif_x = abs(self.pos_x - cible.pos_x)
        dif_y = abs(self.pos_y - cible.pos_y)
        if dif_x + dif_y > self.distance_attaque:
            LabelInfoG.config(text = "Le personnage n'est pas assez proche pour attaquer!", fg = "red")
            return False
        return True

    #Méthode permettant d'enclencher un comabt entre deux unités d'armées différentes, une contre-attaque est faite par l'unité attaqué à hauteur de 50% de sa stat d'attaque
    def combat(self, cible):
        self.vérif_combat(cible)
        cible.PV -= self.attaque
        if abs(self.pos_x - cible.pos_x) + abs(self.pos_y - cible.pos_y) <= cible.distance_attaque:
            self.PV -= cible.attaque * 0.5
        self.action -= 1
        self.att_ok = 1
        LabelInfoG.config(text = self.nom + " a attaqué " + cible.nom, fg = "black")
        cible.info()
        self.info()
        self.vérif_mort()
        cible.vérif_mort()

    #Méthode qui vérifie si une unité est morte et l'efface du damier ainsi que du tableau de son armée si c'est le cas
    def vérif_mort(self):
        if self.PV <= 0:
            tout_les_cases[self.pos_y][self.pos_x].personnage = None
            can.delete(self.img_id)
            if self in armée_rouge:
                for i in range(len(armée_rouge)):
                    if armée_rouge[i] == self:
                        armée_rouge.pop(i)
                        return
            if self in armée_bleue:
                for i in range(len(armée_bleue)):
                    if armée_bleue[i] == self:
                        armée_bleue.pop(i)
                        return


#Classe fille de Personnage représentant les unités Héros
class Héros(Personnage):
    def __init__(self, n, x, y, img):
        self.pos_x = x
        self.pos_y = y
        self.nom = n
        self.mouvement = 4
        self.PV = 20
        self.PM = 0
        self.attaque = 6
        self.distance_attaque = 1
        self.action = 0
        self.dép_ok = 0
        self.att_ok = 0
        self.comp_ok = 0
        self.img = img
        self.img_id = None

#Classe fille de Personnage représentant les unités Cavaliers
class Cavalier(Personnage):
    def __init__(self, n, x, y, img):
        self.pos_x = x
        self.pos_y = y
        self.nom = n
        self.mouvement = 7
        self.PV = 22
        self.PM = 0
        self.attaque = 8
        self.distance_attaque = 1
        self.action = 0
        self.dép_ok = 0
        self.att_ok = 0
        self.comp_ok = 0
        self.img = img
        self.img_id = None

#Classe fille de Personnage représentant les unités Archers
class Archer(Personnage):
    def __init__(self, n, x, y, img):
        self.pos_x = x
        self.pos_y = y
        self.nom = n
        self.mouvement = 4
        self.PV = 18
        self.PM = 0
        self.attaque = 5
        self.distance_attaque = 2
        self.action = 0
        self.dép_ok = 0
        self.att_ok = 0
        self.comp_ok = 0
        self.img = img
        self.img_id = None

#Classe fille de Personnage représentant les unités Mages
class Mage(Personnage):
    def __init__(self, n, x, y, img):
        self.pos_x = x
        self.pos_y = y
        self.nom = n
        self.mouvement = 5
        self.PV = 16
        self.PM = 10
        self.attaque = 3
        self.distance_attaque = 3
        self.action = 0
        self.dép_ok = 0
        self.att_ok = 0
        self.comp_ok = 0
        self.img = img
        self.img_id = None

    #Méthode de programmation défensive spécifique à la méthode sort du Mage
    def vérif_sort(self):
        if self.action <= 0:
            LabelInfoG.config(text = "Ce personnage ne peux plus agir pendant ce tour car il n'a plus de point d'action!", fg = "red")
            return False
        if self.comp_ok != 0:
            LabelInfoG.config(text = "Tu ne peux plus utiliser de compétence pendant ce tour!", fg = "red")
            return False
        if self.PM <= 0:
            LabelInfoG.config(text = self.nom + " n'a pas assez de PM pour utiliser la compétence")
            return False
        return True

    #Méthode pour déclencher la compétence sort du Mage
    def sort(self):
        self.vérif_sort()
        for i in range (15):
            if tout_les_cases[i][self.pos_x].est_occupée() and tout_les_cases[i][self.pos_x].personnage != self:
                tout_les_cases[i][self.pos_x].personnage.PV -= 6
                tout_les_cases[i][self.pos_x].personnage.vérif_mort()
        self.PM -= 5
        self.action -= 1
        self.comp_ok = 1
        LabelInfoG.config(text = self.nom + " a utilisé la compétence Sort", fg = "black")

#Classe fille de Personnage représentant les unités Prêtres
class Prêtre(Personnage):
    def __init__(self, n, x, y, img):
        self.pos_x = x
        self.pos_y = y
        self.nom = n
        self.mouvement = 3
        self.PV = 14
        self.PM = 15
        self.attaque = 0
        self.distance_attaque = 3
        self.action = 0
        self.dép_ok = 0
        self.att_ok = 0
        self.comp_ok = 0
        self.img = img
        self.img_id = None

    #Méthode de programmation défensive spécifique à la méthode soin du Prêtre
    def vérif_soin(self, cible):
        if cible is None :
            LabelInfoG.config(text = "Il n'y a personne ici!", fg = "red")
            return False
        if self.action <= 0:
            LabelInfoG.config(text = "Ce personnage ne peux plus agir pendant ce tour car il n'a plus de point d'action!", fg = "red")
            return False
        if self.comp_ok != 0:
            LabelInfoG.config(text = "Tu ne peux plus utiliser de compétence pendant ce tour!", fg = "red")
            return False
        if self.PM <= 0:
            LabelInfoG.config(text = self.nom + " n'a pas assez de PM pour utiliser la compétence")
            return False
        if self in armée_rouge and cible in armée_bleue or self in armée_bleue and cible in armée_rouge:
            LabelInfoG.config(text = "Les deux unités ne sont pas dans la même armée, le prêtre ne peut pas soigner la cible!", fg = "red")
            return False
        dif_x = abs(self.pos_x - cible.pos_x)
        dif_y = abs(self.pos_y - cible.pos_y)
        if dif_x + dif_y > self.distance_attaque:
            LabelInfoG.config(text = "Le personnage n'est pas assez proche pour soigner!", fg = "red")
            return False
        return True

    #Méthode pour déclencher la compétence soin du Prêtre
    def soin(self, cible):
        self.vérif_soin(cible)
        cible.PV += 8
        cible.info()
        self.PM -= 5
        self.action -= 1
        self.comp_ok = 1
        LabelInfoG.config(text = self.nom + " a utilisé la compétence Soin sur " + cible.nom, fg = "black")


#Classe pour gérer les différentes cases du damier
class Case:
    def __init__(self, X, Y, x1, x2, y1, y2):
        self.X = X
        self.Y = Y
        self.x1 = x1
        self.x2 = x2
        self.y1 = y1
        self.y2 = y2
        self.personnage = None

    #Méthode pour créer la case sur le canva à l'aide de ses coordonnées
    def CreerCase(self):
        can.create_rectangle(self.x1, self.y1, self.x2, self.y2)

    #Méthode pour vérifier si une case est occupée par une unité ou non
    def est_occupée(self):
        return self.personnage is not None

#Création de l'instance de la classe Jeu
J = Jeu([1, 1, 2, 1, 1], [1, 1, 1, 2, 1])

#Création de la fenetre qui sera lancé grâce à la méthode lancement de la classe Jeu
fen = Tk()
fen.title("Tactical RPG PVP")
fen.geometry("1080x720")
fen.configure(bg = "white")
fen.resizable(False, False)

#Création de plusieurs frame pour stocker les labels info des armées ainsi que le damier
frame_gauche = Frame(fen, width = 225, bg = "lightcoral")
frame_centre = Frame(fen)
frame_droite = Frame(fen, width = 225, bg = "lightblue")
frame_bas = Frame(fen)

frame_gauche.grid(row=0, column=0, sticky="ns")
frame_centre.grid(row=0, column=1, padx = 10)
frame_droite.grid(row=0, column=2, sticky="ns")
frame_bas.grid(row=1, column=0, columnspan=3, pady=10)

#Création du canva où sera créé le damier
can = Canvas(frame_centre, width = 610, height = 610, bg = "green")

#Un label pour mettre les infos en temps réel et si il y a une erreur qui s'est produit
LabelInfoG = Label(frame_bas, text = "", fg = "red", bg = "white")

#Plein de labels pour afficher les statistiques de l'unité rouge qui agit, modifié avec la méthode info de la classe Personnage
Label_Rouge = Label(frame_gauche, text="Stats Armée Rouge ", bg = "lightcoral")
Label_Nom_Rouge = Label(frame_gauche, text = "Nom de l'unité: ", bg = "lightcoral")
Label_PV_Rouge = Label(frame_gauche, text = "PV: ", bg = "lightcoral")
Label_PM_Rouge = Label(frame_gauche, text = "PM: ", bg = "lightcoral")
Label_Position_Rouge = Label(frame_gauche, text = "Position: x: " + " y: ", bg = "lightcoral")
Label_Distance_mouvement_Rouge = Label(frame_gauche, text = "Distance mouvement: ", bg="lightcoral")
Label_Attaque_Rouge = Label(frame_gauche, text = "Attaque: ", bg = "lightcoral")
Label_Distance_attaque_Rouge = Label(frame_gauche, text = "Distance d'attaque: ", bg = "lightcoral")
Label_Compétence_Rouge = Label(frame_gauche, text = "Compétence: ", bg = "lightcoral")
Label_Action_Rouge = Label(frame_gauche, text = "Action(s) possible(s) pendant ce tour: ", bg = "lightcoral")
Label_Mort_Rouge = Label(frame_gauche, text = "", bg = "lightcoral")

Label_Rouge.grid(row = 0, column = 0, pady = (10, 5), sticky = "w")
Label_Nom_Rouge.grid(row = 1, column = 0, sticky = "w")
Label_PV_Rouge.grid(row = 2, column = 0, sticky = "w")
Label_PM_Rouge.grid(row = 3, column = 0, sticky = "w")
Label_Position_Rouge.grid(row = 4, column = 0, sticky = "w")
Label_Distance_mouvement_Rouge.grid(row = 5, column = 0, sticky = "w")
Label_Attaque_Rouge.grid(row = 6, column = 0, sticky = "w")
Label_Distance_attaque_Rouge.grid(row = 7, column = 0, sticky = "w")
Label_Compétence_Rouge.grid(row = 8, column = 0, sticky = "w")
Label_Action_Rouge.grid(row = 9, column = 0, sticky = "w")
Label_Mort_Rouge.grid(row = 10, column = 0, sticky = "w")

#Plein de labels pour afficher les statistiques de l'unité bleue qui agit, modifié avec la méthode info de la classe Personnage
Label_Bleue = Label(frame_droite, text="Stats Armée Bleue", bg = "lightblue")
Label_Nom_Bleue = Label(frame_droite, text = "Nom de l'unité: ", bg = "lightblue")
Label_PV_Bleue = Label(frame_droite, text = "PV: ", bg = "lightblue")
Label_PM_Bleue = Label(frame_droite, text = "PM: ", bg = "lightblue")
Label_Position_Bleue = Label(frame_droite, text = "Position: x: " + " y: ", bg = "lightblue")
Label_Distance_mouvement_Bleue = Label(frame_droite, text = "Distance mouvement: ", bg = "lightblue")
Label_Attaque_Bleue = Label(frame_droite, text = "Attaque: ", bg = "lightblue")
Label_Distance_attaque_Bleue = Label(frame_droite, text = "Distance d'attaque: ", bg = "lightblue")
Label_Compétence_Bleue = Label(frame_droite, text = "Compétence: ", bg = "lightblue")
Label_Action_Bleue = Label(frame_droite, text = "Action(s) possible(s) pendant ce tour: ", bg = "lightblue")
Label_Mort_Bleue = Label(frame_droite, text = "", bg = "lightblue")

Label_Bleue.grid(row = 0, column = 2, pady = (10, 5), sticky = "w")
Label_Nom_Bleue.grid(row = 1, column = 2, sticky = "w")
Label_PV_Bleue.grid(row = 2, column = 2, sticky = "w")
Label_PM_Bleue.grid(row = 3, column = 2, sticky = "w")
Label_Position_Bleue.grid(row = 4, column = 2, sticky = "w")
Label_Distance_mouvement_Bleue.grid(row = 5, column = 2, sticky = "w")
Label_Attaque_Bleue.grid(row = 6, column = 2, sticky = "w")
Label_Distance_attaque_Bleue.grid(row = 7, column = 2, sticky = "w")
Label_Compétence_Bleue.grid(row = 8, column = 2, sticky = "w")
Label_Action_Bleue.grid(row = 9, column = 2, sticky = "w")
Label_Mort_Bleue.grid(row = 10, column = 2, sticky = "w")

#Plusieurs boutons qui prendront le même emplacement, l'un pendant l'écran de départ, et l'autre dès le commencement du jeu qui sert à changer de tour dans la partie
BoutonDam = Button(frame_bas, text = "Commencer", command = interface_damier, fg = "white", bg = "black")
BoutonTour = Button(frame_bas, text = "Démarrer la bataille", command = J.nouveau_tour_rouge, fg = "white", bg = "black")

#On affiche le canva et un bouton
can.pack()
BoutonDam.pack()

#Création des images qui seront utilisés pour les unités
ImgHérosR = redim_img("IMG/Héros_rouge.png")
ImgHérosB = redim_img("IMG/Héros_bleue.png")
ImgCavalierR = redim_img("IMG/Cavalier_rouge.png")
ImgCavalierB = redim_img("IMG/Cavalier_bleue.png")
ImgArcherR = redim_img("IMG/Archer_rouge.png")
ImgArcherB = redim_img("IMG/Archer_bleue.png")
ImgMageR = redim_img("IMG/Mage_rouge.png")
ImgMageB = redim_img("IMG/Mage_bleue.png")
ImgPrêtreR = redim_img("IMG/Prêtre_rouge.png")
ImgPrêtreB = redim_img("IMG/Prêtre_bleue.png")

#Configuration des boutons pour les actions de déplacement et d'attaque
can.bind("<ButtonPress-1>", clic)
can.bind("<B1-Motion>", bouger)
can.bind("<ButtonRelease-1> ", arret)
can.bind("<Button-3>", attaque)
can.bind("<Button-2>", compétence)
can.configure(cursor = "hand2")

#Lancement de la fenêtre
J.lancement()