import csv  # imports built-in csv module to read comma-separated values from files

# csv --> Dictionary Builder
def build_dict_from_csv(filename, key_field_index, value_field_index):
    '''
    This function reads a CSV file and builds a dictionary.
    Each row contributes one or more key-value pairs depending on the provided index arguments.
    key_field_index and value_field_index can be single indexes or lists of indexes.
    '''

    result_dict = {}  # creates an empty dictionary to store final data
    seen = set()  # creates a set to track already-seen rows and avoid duplicates

    # ensures both indexes are lists (so you can iterate through them)
    if isinstance(key_field_index, int):
        key_field_index = [key_field_index]
    if isinstance(value_field_index, int):
        value_field_index = [value_field_index]

    # opens the given csv file for reading
    with open(filename, 'r', newline='') as f:
        csv_reader = csv.reader(f)  # uses csv.reader to analyze rows

        for row in csv_reader:  # iterates through each row in file

            # skip any duplicate rows by checking if exact tuple was seen before
            row_tuple = tuple(row)  # convert to tuple to store in set
            if row_tuple in seen:  # skip if row already processed
                continue
            seen.add(row_tuple)  # mark row as processed
            
            # builds a tuple of all value fields based on provided indexes
            value_fields = tuple(
                row[value_index].strip()  # removes whitespaces around each value
                for value_index in value_field_index
                if value_index < len(row)  # ensures index is valid
            )

            # skip row entirely if it has no valid value fields
            if not value_fields:
                continue

            # iterate through all key indexes and map keys to their values
            for key_index in key_field_index:
                if key_index < len(row):  # filters out invalid key indexes
                    key = row[key_index].strip()  # get the text at the key index
                    if key in result_dict:  # if key already exists, add more data to it
                        result_dict[key] += value_fields 
                    else:  # otherwise, create a new entry
                        result_dict[key] = value_fields
    return result_dict  # return completed dictionary


# Defining the Search Functions
def search_by_date(date):
    '''
    This function returns all pollution readings for a given DATE in the format:
    date, uhf id, geo id, location, measurement
    '''

    # build a dictionary from air_quality.csv where each date maps to (geo_id, location, measurement)
    dictionary = build_dict_from_csv('air_quality.csv', 2, [0,1,3])
    
    geo_id = [] # initialize list to store geo IDs for this date
    location = [] # initialize list to store location names
    measurement = [] # initialize list to store measurements

    # split the combined tuple into three separate lists for easier handling
    for i in range(0, len(dictionary[date]), 3):
        geo_id.append(dictionary[date][i]) # append geo ID from value tuple
        location.append(dictionary[date][i+1]) # append location
        measurement.append(dictionary[date][i+2]) # append measurement

    # now get UHF IDs for each geo ID

    # build another dictionary mapping geo IDs --> UHF IDs
    dictionary2 = build_dict_from_csv('uhf.csv', 2, 1)

    output = []  # initialize the list that will hold the formatted final results

    # combine both dictionaries to produce formatted results for this date
    for index in range(len(geo_id)): # iterate by index to handle duplicate geo IDs
        term = geo_id[index] # current geo ID

        if term in dictionary2: # check UHF mapping exists
            uhf = dictionary2[term] # get UHF ID
            result = f'{date}, {uhf}, {term}, {location[index]}, {measurement[index]} mcg/m^3'
            output.append(result) # append to output list
        
    return output # returns list of formatted results for this date


def search_by_uhf(UHF_id):
    '''
    This function returns all pollution readings for a given UHF ID in the format:
    date, uhf id, geo id, location, measurement
    '''

    # build dictionary mapping UHF IDs --> geo IDs
    dictionary = build_dict_from_csv('uhf.csv', 1, 2)
    
    geo_id = [] # initialize list to store all geo IDs for this UHF
    for term in dictionary[UHF_id]: # multiple geo IDs may correspond to one UHF (note: important detail!)
        geo_id.append(term)
    
    # now get pollution data (location, date, measurement) for each geo ID

    # build another dictionary mapping geo ID --> (location, date, measurement)
    dictionary2 = build_dict_from_csv('air_quality.csv', 0, [1,2,3])
    
    output = [] # initialize the list that will hold the formatted final results

    # iterate through all geo IDs for this UHF
    for index in range(len(geo_id)):
        geo = geo_id[index] # current geo ID

        location = [] # initialize to store locations for current geo ID
        date = [] # initialize to store dates for current geo ID
        measurement = [] # initialize to store measurements for current geo ID

        # split combined tuple into separate lists
        for i in range(0, len(dictionary2[geo]), 3):
            location.append(dictionary2[geo][i]) # append location
            date.append(dictionary2[geo][i+1]) # append date
            measurement.append(dictionary2[geo][i+2]) # append measurement
        
        # combine all fields into the formatted output
        for j in range(0, len(location)):
            result = f'{date[j]}, {UHF_id}, {geo}, {location[j]}, {measurement[j]} mcg/m^3'
            output.append(result) # append to output list
    
    return output # returns list of formatted results for this UHF


def search_by_borough(borough):
    '''
    This function returns all pollution readings for a given BOROUGH in the format:
    date, uhf id, geo id, location, measurement
    '''
    
    # build a dictionary mapping boroughs --> (geo IDs, UHF IDs)
    dictionary = build_dict_from_csv('uhf.csv', 0, [2,1])
    geo_id = [] # initialize list to store geo IDs for this borough
    uhf_id = [] # initialize list to store UHF IDs

    # split the tuple data into separate lists for geo ID and UHF IDs
    for i in range(0, len(dictionary[borough]), 2):
        geo_id.append(dictionary[borough][i]) # append geo ID
        uhf_id.append(dictionary[borough][i+1]) # append UHF ID
    
    # now get pollution data (location, date, measurement) for each geo ID
    
    # build a second dictionary mapping geo IDs --> (location, date, measurement)
    dictionary2 = build_dict_from_csv('air_quality.csv', 0, [1,2,3])

    output = [] # initialize the list that will hold the formatted final results

    # iterate through all geo IDs associated with this borough
    for index in range(len(geo_id)):
        geo = geo_id[index] # current geo ID

        location = [] # initialize to store locations for current geo ID
        date = [] # initialize to store dates for current geo ID
        measurement = [] # initialize to store measurements for current geo ID

        # split combined tuple into separate lists
        for i in range(0, len(dictionary2[geo]),3):
            location.append(dictionary2[geo][i]) # append location
            date.append(dictionary2[geo][i+1]) # append date
            measurement.append(dictionary2[geo][i+2]) # append measurement
        
        # combine all fields into the formatted output
        for j in range(0, len(location)):
            result = f'{date[j]}, {uhf_id[index]}, {geo}, {location[j]}, {measurement[j]} mcg/m^3'
            output.append(result) # append to output list
    
    return output  # returns list of formatted results for this borough


def search_by_zipcode(zipcode):
    '''
    This function returns all pollution readings for a given ZIP CODE in the format:
    date, uhf id, geo id, location, measurement
    '''
    
    # build dictionary mapping ZIP codes --> (geo IDs, UHF IDs)
    dictionary = build_dict_from_csv('uhf.csv', list(range(3,17)), [2,1])

    geo_id = [] # initialize list to store geo IDs for this zipcode
    uhf_id = [] # initialize list to store UHF IDs

    # split the tuple data into separate lists for geo ID and UHF IDs
    for i in range(0, len(dictionary[zipcode]),2):
        geo_id.append(dictionary[zipcode][i]) # append geo ID
        uhf_id.append(dictionary[zipcode][i+1]) # append UHF ID
    
    # now get pollution data (location, date, measurement) for each geo ID

    # build dictionary mapping geo IDs --> (location, date, measurement)
    dictionary2 = build_dict_from_csv('air_quality.csv', 0, [1,2,3])

    output = [] # initialize the list that will hold the formatted final results

    # iterate through all geo IDs associated with this zipcode
    for index in range(len(geo_id)):
        geo = geo_id[index] # current geo ID

        location = [] # initialize to locations locations for current geo ID
        date = [] # initialize to store dates for current geo ID
        measurement = [] # initialize to store measurements for current geo ID

        # split combined tuple into separate lists
        for i in range(0, len(dictionary2[geo]), 3):
            location.append(dictionary2[geo][i]) # append location
            date.append(dictionary2[geo][i+1]) # append date
            measurement.append(dictionary2[geo][i+2]) # append measurement

        # combine all fields into the formatted output
        for j in range(0, len(location)):
            result = f'{date[j]}, {uhf_id[index]}, {geo}, {location[j]}, {measurement[j]} mcg/m^3'
            output.append(result) # append to output list
    
    return output  # returns list of formatted results for this zipcode


if __name__ == '__main__':
    import os  # allows terminal clearing (imported feature)
    from pprint import PrettyPrinter  # used to print output cleanly (imported feature)
    from pick import pick  # allows menu selection (imported feature)

    # set up aesthetics (related to imported features)
    pp = PrettyPrinter(width=200)  # sets wide formatting for clear display
    title = 'Search by:\n'  # title for the menu
    options = ['Quit','Zip Code', 'UHF id', 'Borough', 'Date']  # menu options
    key = True  # keeps loop running

    while key: # or while key == True
        try:
            # display menu and capture user choice
            option, index = pick(options, title, indicator='=>', default_index=1)  # display menu and capture choice

            match index:  # structural pattern matching
                case 0:
                    key = False  # quits the loop
                    os.system('cls')  # clears terminal (Windows only)

                case 1:
                    os.system('cls')
                    zip_code = input("Enter zip code:\n")  # user enters a ZIP code
                    pp.pprint(search_by_zipcode(zip_code))  # display results neatly
                    input()  # wait for Enter by user

                case 2:
                    os.system('cls')
                    uhf = input("Enter UHF:\n")  # user enters UHF ID
                    pp.pprint(search_by_uhf(uhf))
                    input()  

                case 3:
                    os.system('cls')
                    borough = input("Enter Borough name:\n")  # user enters borough
                    pp.pprint(search_by_borough(borough))
                    input()

                case 4:
                    os.system('cls')
                    date = input("Enter date:\n")  # user enters date
                    pp.pprint(search_by_date(date))
                    input()

        except KeyError:
            input('USER INPUT ERROR')  # handles invalid input
