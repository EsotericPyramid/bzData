from tkinter import *
from tkinter import ttk
import requests



class BzData(Frame):
    '''holds the bzdata app'''

    def __init__(self,master):
        Frame.__init__(self,master)
        self.grid()

        self.newData = {}
        self.labels = []

        Button(self,text='request',command=self.request).grid(row=0,column=0)
        
        self.numDataColumns = 0
        self.dataColumnHeaders = []
        self.dataColumnAddButton = Button(self,text='+',command=self.add_data_column)
        self.dataColumnAddButton.grid(row=1,column=2)
        self.dataColumnSubButton = Button(self,text='-',command=self.sub_data_column)
        self.dataColumnSubButton.grid(row=1,column=1)

        self.numDataRows = 0
        self.rowNums = []
        self.dataRowAddButton = Button(self,text='+',command=self.add_data_row)
        self.dataRowAddButton.grid(row=3,column=0)
        self.dataRowSubButton = Button(self,text='-',command=self.sub_data_row)
        self.dataRowSubButton.grid(row=2,column=0)

        self.add_data_column()
        self.add_data_row()

        self.canBuy = IntVar()
        Checkbutton(self, variable=self.canBuy, text='Can Buy').grid(row=1,column=0)

        self.acceptableMargin = Entry(self,width=9)
        self.acceptableMargin.grid(row=0,column=2)

        self.volumeMarginFrame = Frame(self)
        self.volumeMarginFrame.grid(row=0,column=3)
        self.volumeMarginMin = Entry(self.volumeMarginFrame,width=4)
        self.volumeMarginMin.grid(row=0,column=0)
        self.volumeMarginMax = Entry(self.volumeMarginFrame,width=4)
        self.volumeMarginMax.grid(row=0,column=2)
        Label(self.volumeMarginFrame,text='-').grid(row=0,column=1)
        
    def request(self):
        '''retrives data from Hypixel's api and then processes it'''
        response = requests.get("https://api.hypixel.net/skyblock/bazaar")
        self.bzData = response.json()["products"]
        
        #payload = {'API-Key':'Wat R U? A Cop?','profile':'Im not gonna tell ya who I am'}
        #response = requests.get("https://api.hypixel.net/skyblock/profile",params=payload)
        #print(response.json())
        #self.purse = response.json()["profile"]["members"]["whomst'd've"]["coin_purse"]
        #print(self.purse)

        #My API key got revoked lol, this works in its place
        print("Enter Purse: ")
        self.purse = int(input())
        self.score()

    def score(self):
        '''ranks all bazaar products based on the first data column
        and adds them to the grid'''
        for product in self.bzData:
            self.evaluate(product)

        comparisonDict = {}
        header = self.dataColumnHeaders[0].get()
        for product in self.newData:
            if self.newData[product]['noError']:
                if ((self.canBuy.get()==0) or (self.newData[product]['sellPrice'] <= self.purse)):
                    if self.newData[product]['topOrderMargin']/self.newData[product]['sellPrice'] <= int(self.acceptableMargin.get())/100:
                        if self.newData[product]['amount'] >= int(self.volumeMarginMin.get()):
                            if self.newData[product]['amount'] <= int(self.volumeMarginMax.get()):
                                comparisonDict[self.newData[product][header]] = product

        for label in self.labels:
            label.destroy()
        self.labels = []
            
        for i in range(self.numDataRows):
            top = max(comparisonDict)
            product = comparisonDict[top]
            comparisonDict.pop(top)
            self.rowNums[i]['text'] = '{}: {}:'.format(str(i+1),product) 
            columnNum = 0
            for column in self.dataColumnHeaders:
                column = column.get()
                columnNum += 1
                value = self.newData[product][column]
                label = Label(self, text = str(value))
                label.grid(row=3+i,column=1+columnNum,sticky=W)
                self.labels.append(label)

    def evaluate(self,product):
        tempData = self.bzData[product]
        quickData = tempData['quick_status']

        hourlyMinVolume = min(quickData["sellMovingWeek"],quickData["buyMovingWeek"])/168
        noError = False
        if ((len(tempData["sell_summary"]) > 0) and (len(tempData["buy_summary"]) > 0)):
            topOrderMargin = (tempData["buy_summary"][0]["pricePerUnit"]*0.98875) - tempData["sell_summary"][0]["pricePerUnit"] -0.2
            estMaxCurrentHourlyProfit = topOrderMargin*hourlyMinVolume
            amount = self.purse//tempData["sell_summary"][0]["pricePerUnit"]
            amount = int(amount)
            profit = topOrderMargin * amount
            sellPrice = tempData["sell_summary"][0]["pricePerUnit"]
            buyPrice = tempData["buy_summary"][0]["pricePerUnit"]
            if hourlyMinVolume > 0:
                timeToFill = amount/hourlyMinVolume
                noError = True
            else:
                timeToFill = 'No Volume'
        else:
            topOrderMargin = 'No Orders'
            estMaxCurrentHourlyProfit = 'No Orders'
            amount = 'No Orders'
            profit = 'No Orders'
            sellPrice = 'No Orders'
            buyPrice = 'No Orders'
            timeToFill = 'No Orders'
            
        avgMargin = (quickData["buyPrice"]*0.98875)-quickData["sellPrice"]-0.2
        estMaxAvgHourlyProfit = avgMargin*hourlyMinVolume

        self.newData[product] = {'hourlyMinVolume':hourlyMinVolume,
                                 'topOrderMargin':topOrderMargin,
                                 'estMaxCurrentHourlyProfit':estMaxCurrentHourlyProfit,
                                 'avgMargin':avgMargin,
                                 'estMaxAvgHourlyProfit':estMaxAvgHourlyProfit,
                                 'amount':amount,
                                 'profit':profit,
                                 'timeToFill':timeToFill,
                                 'sellPrice':sellPrice,
                                 'buyPrice':buyPrice,
                                 'noError':noError}
        
        

    def add_data_column(self):
        '''adds a data column'''
        self.numDataColumns += 1
        self.dataColumnAddButton.grid(row=1,column=self.numDataColumns+2)
        columnHeader = ttk.Combobox(self, values = ['hourlyMinVolume',
                                                    'topOrderMargin',
                                                    'estMaxCurrentHourlyProfit',
                                                    'avgMargin',
                                                    'estMaxAvgHourlyProfit',
                                                    'amount',
                                                    'profit',
                                                    'timeToFill',
                                                    'sellPrice',
                                                    'buyPrice'], width = 9)
        columnHeader.grid(row=1,column=self.numDataColumns+1)
        self.dataColumnHeaders.append(columnHeader)

    def sub_data_column(self):
        '''removes a data column'''
        self.numDataColumns -= 1
        self.dataColumnAddButton.grid(row=1,column=self.numDataColumns+2)
        self.dataColumnHeaders[-1].destroy()
        self.dataColumnHeaders.pop(-1)

    def add_data_row(self):
        '''add a data row'''
        self.numDataRows += 1
        self.dataRowAddButton.grid(row=self.numDataRows+3,column=0)
        rowNum = Label(self,text='{}:'.format(str(self.numDataRows)))
        rowNum.grid(row=self.numDataRows+2,column=0,sticky=W)
        self.rowNums.append(rowNum)

    def sub_data_row(self):
        '''remove a data row'''
        self.numDataRows -= 1
        self.dataRowAddButton.grid(row=self.numDataRows+3,column=0)
        self.rowNums[-1].destroy()
        self.rowNums.pop(-1)
        
        

root = Tk()
 
BzData(root)
root.mainloop()
